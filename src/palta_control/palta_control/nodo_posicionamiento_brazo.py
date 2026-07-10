"""Nodo de posicionamiento reactivo del brazo: servidor de la acción PosicionarBrazo.

Ejecuta el ciclo del Cap. 4: escaneo (rotando las articulaciones finales y
capturando profundidad -> OctoMap) -> RRT* de ascenso (con colisión y distancia
segura) -> avanzar/retroceder/inviable, hasta que el efector alcanza la altura
objetivo (cerca del máximo, error <= tolerancia).

Modos de ascenso:
  - "guiado"   : ascenso vertical guiado (el efector sube en línea recta; solo
                 invoca el RRT* para rodear una rama que bloquee el frente).
                 Es el modo por defecto: predecible y limpio para el demo.
  - "reactivo" : ciclo reactivo escaneo -> RRT* completo (método general
                 documentado en la tesis).
"""

from __future__ import annotations

import math
import time

import numpy as np
import rclpy
from rclpy.action import ActionServer
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from sensor_msgs.msg import CameraInfo, Image, JointState
from std_srvs.srv import Trigger

from palta_interfaces.action import PosicionarBrazo

from palta_core.geometria import altura_efector, matriz_efector, origenes_eslabones
from palta_core.orientacion import orientar_camara_hacia
from palta_perception.mapa_ocupacion import MapaOcupacion
from palta_perception.nube_profundidad import integrar_profundidad_en_mapa
from palta_perception.obstaculos import mapa_desde_cilindros
from palta_planning.colision import configuracion_libre, punto_libre
from palta_planning.modelo_colision_brazo import puntos_brazo
from palta_planning.rrt_estrella import planificar_ascenso
from .logica_brazo_reactivo import (
    Reaccion,
    ascenso_vertical_guiado,
    ejecutar_ascenso_reactivo,
)

# Límites articulares del UR5 (rad). Ajustar si tu robot difiere.
LIMITES_ARTICULARES = np.array([[-math.pi, math.pi]] * 6)


class NodoPosicionamientoBrazo(Node):
    """Eleva el módulo de inspección con planeamiento reactivo + RRT* de ascenso."""

    def __init__(self):
        super().__init__("nodo_posicionamiento_brazo")
        self.declare_parameter("altura_objetivo", 1.20)      # por encima del máximo -> maximiza
        self.declare_parameter("tolerancia", 0.10)
        self.declare_parameter("distancia_segura", 0.08)
        self.declare_parameter("puntos_colision", 4)
        self.declare_parameter("resolucion_mapa", 0.02)
        self.declare_parameter("submuestreo", 8)
        self.declare_parameter("profundidad_maxima_mapa", 2.5)   # ignora lo muy lejano
        self.declare_parameter("z_minimo_mapa", 0.0)             # ignora piso/plataforma (marco base)
        self.declare_parameter("profundidad_minima_mapa", 0.20)  # ignora lo cercano (auto-captura del brazo)
        self.declare_parameter("max_ciclos", 30)
        self.declare_parameter("epsilon_progreso", 0.003)      # mínimo avance por ciclo
        self.declare_parameter("paciencia", 8)                 # ciclos sin avance antes de parar
        self.declare_parameter("banda_altura", 0.18)           # ventana amplia: prioriza CENTRADO
        self.declare_parameter("max_pasos_avance", 1)          # un paso por ciclo: ascenso controlado
        self.declare_parameter("modo", "guiado")               # "guiado" (vertical) o "reactivo" (RRT*)
        self.declare_parameter("dz_guiado", 0.03)              # subida objetivo por ciclo (m)
        self.declare_parameter("muestras_guiado", 40)          # candidatos por ciclo de la busqueda local
        self.declare_parameter("paso_guiado", 0.15)            # perturbacion articular por candidato (rad)
        self.declare_parameter("max_iteraciones_rrt", 400)
        self.declare_parameter("indices_ascenso", [0, 1, 2])   # solo hombro/codo ascienden
        self.declare_parameter("rango_joint1", 0.4)            # giro maximo de la base (rad, +/-)
        self.declare_parameter("peso_horizontal", 2.0)         # balance subir recto <-> moverse
        self.declare_parameter("paso_libre", 0.25)             # paso moderado
        self.declare_parameter("paso_cerca", 0.12)             # paso pequeño cerca de ramas
        self.declare_parameter("umbral_libre", 0.30)           # distancia para considerar "despejado"
        self.declare_parameter("z_piso_brazo", -0.05)          # el brazo no baja de aquí (plataforma)
        self.declare_parameter("radio_tubo", 0.12)             # tubo vertical: desvío máx del efector
        self.declare_parameter("tiempo_movimiento", 1.5)
        self.declare_parameter("tiempo_captura", 0.5)
        self.declare_parameter("indices_munyeca", [3, 4])        # joint4+joint5 orientan la cámara
        self.declare_parameter("eje_optico_camara", [0.0, 0.0, 1.0])  # eje de visión en su marco
        self.declare_parameter("indice_barrido", 3)             # joint4: barre la vista
        self.declare_parameter("offsets_barrido_grados", [-45.0, -20.0, 0.0, 20.0, 45.0])  # cobertura amplia
        self.declare_parameter("offset_camara_z", 0.05)      # cámara sobre la brida
        self.declare_parameter("usar_mapa_real", True)         # obstaculos ground-truth de la escena
        self.declare_parameter("escaneo_visual", True)         # mueve la camara (se ve explorando) sin tocar el mapa
        self.declare_parameter("zmq_host", "localhost")
        self.declare_parameter("zmq_puerto", 23000)
        self.declare_parameter("prefijo_obstaculo", "rama")
        self.declare_parameter("radio_rama", 0.05)             # radio efectivo (incluye holgura)
        self.declare_parameter("largo_rama", 0.6)

        self._config_actual = np.zeros(6)
        self._profundidad = None
        self._intrinseca = None
        self._mapa = MapaOcupacion(self.get_parameter("resolucion_mapa").value)
        self._config_alcanzada = None
        self._xy_tubo = None
        self._T_brida_camara = np.eye(4)
        self._T_brida_camara[2, 3] = self.get_parameter("offset_camara_z").value

        grupo = ReentrantCallbackGroup()
        self.create_subscription(JointState, "/arm/joint_states",
                                 self._al_recibir_articulaciones, 10, callback_group=grupo)
        self.create_subscription(Image, "/camera/depth",
                                 self._al_recibir_profundidad, 1, callback_group=grupo)
        self.create_subscription(CameraInfo, "/camera/camera_info",
                                 self._al_recibir_info, 1, callback_group=grupo)
        self._pub_brazo = self.create_publisher(JointState, "/arm/joint_cmd", 10)
        self._cliente_captura = self.create_client(Trigger, "/camera/capturar",
                                                   callback_group=grupo)
        self._servidor = ActionServer(self, PosicionarBrazo, "posicionar_brazo",
                                      self._ejecutar, callback_group=grupo)
        self.get_logger().info("Nodo de posicionamiento reactivo listo.")

    # ------------------------------------------------------------- callbacks
    def _al_recibir_articulaciones(self, mensaje: JointState) -> None:
        if mensaje.position:
            self._config_actual = np.array(mensaje.position)

    def _al_recibir_profundidad(self, mensaje: Image) -> None:
        datos = np.frombuffer(bytes(mensaje.data), dtype=np.float32)
        self._profundidad = datos.reshape((mensaje.height, mensaje.width))

    def _al_recibir_info(self, mensaje: CameraInfo) -> None:
        self._intrinseca = np.array(mensaje.k).reshape(3, 3)

    # ------------------------------------------------------------- primitivas
    def _mover_a(self, configuracion: np.ndarray) -> None:
        self._pub_brazo.publish(JointState(position=list(configuracion)))
        time.sleep(self.get_parameter("tiempo_movimiento").value)

    def _capturar(self) -> None:
        if not self._cliente_captura.service_is_ready():
            self._cliente_captura.wait_for_service(timeout_sec=2.0)
        futuro = self._cliente_captura.call_async(Trigger.Request())
        inicio = time.time()
        while not futuro.done() and time.time() - inicio < 3.0:
            time.sleep(0.02)
        time.sleep(self.get_parameter("tiempo_captura").value)

    # ------------------------------------------------------------- ciclo
    def _escanear(self, configuracion: np.ndarray) -> None:
        """Orienta la cámara hacia +z (arriba) y barre integrando al OctoMap."""
        indices = self.get_parameter("indices_munyeca").value
        eje = self.get_parameter("eje_optico_camara").value
        # Reactivo: ajusta la muñeca para que la cámara mire hacia arriba.
        q_arriba = orientar_camara_hacia(configuracion, indices, eje_local=eje)
        self._mover_a(q_arriba)
        indice_barrido = self.get_parameter("indice_barrido").value
        for offset in self.get_parameter("offsets_barrido_grados").value:
            q = np.array(q_arriba, dtype=float)
            q[indice_barrido] += math.radians(offset)   # barre la vista para cubrir más
            self._mover_a(q)
            self._capturar()
            if self._profundidad is not None and self._intrinseca is not None:
                transformacion = matriz_efector(q)   # pose calibrada de la camara
                integrar_profundidad_en_mapa(
                    self._mapa, self._profundidad, self._intrinseca, transformacion,
                    submuestreo=self.get_parameter("submuestreo").value,
                    profundidad_maxima=self.get_parameter("profundidad_maxima_mapa").value,
                    z_minimo=self.get_parameter("z_minimo_mapa").value,
                    profundidad_minima=self.get_parameter("profundidad_minima_mapa").value)
        self._mover_a(configuracion)   # regresa a la configuración base

    def _leer_mapa_real(self):
        """Lee las ramas de la escena (CoppeliaSim) y arma el OctoMap ground-truth."""
        from coppeliasim_zmqremoteapi_client import RemoteAPIClient
        sim = RemoteAPIClient(self.get_parameter("zmq_host").value,
                              self.get_parameter("zmq_puerto").value).require("sim")
        base = sim.getObject("/brazo")
        prefijo = self.get_parameter("prefijo_obstaculo").value
        radio = self.get_parameter("radio_rama").value
        largo = self.get_parameter("largo_rama").value
        cilindros = []
        indice = 0
        while True:
            try:
                handle = sim.getObject(f"/{prefijo}_{indice}")
            except Exception:   # noqa: BLE001
                break
            posicion = sim.getObjectPosition(handle, base)
            matriz = sim.getObjectMatrix(handle, base)
            eje = [matriz[2], matriz[6], matriz[10]]      # eje del cilindro = z local
            cilindros.append({"centro": posicion, "eje": eje,
                              "largo": largo, "radio": radio})
            indice += 1
        return mapa_desde_cilindros(cilindros, self.get_parameter("resolucion_mapa").value)

    def _posicion_efector(self, configuracion: np.ndarray) -> np.ndarray:
        """Posición 3D del efector (para el ascenso vertical guiado)."""
        return matriz_efector(np.asarray(configuracion, float))[:3, 3]

    def _desviacion_efector(self, configuracion: np.ndarray) -> float:
        """Desviación horizontal del EFECTOR respecto al eje vertical inicial (para volver a la recta)."""
        xy = matriz_efector(np.asarray(configuracion, float))[:2, 3]
        referencia = self._xy_tubo if self._xy_tubo is not None else np.zeros(2)
        return float(np.linalg.norm(xy - referencia))

    def _distancia_a_obstaculos(self, configuracion: np.ndarray) -> float:
        """Distancia mínima del cuerpo del brazo a un obstáculo del mapa (inf si vacío)."""
        if self._mapa.cantidad_ocupados() == 0:
            return float("inf")
        densidad = self.get_parameter("puntos_colision").value
        return min(self._mapa.distancia_a_ocupado(p)
                   for p in puntos_brazo(configuracion, densidad))

    def _escanear_visual(self, configuracion: np.ndarray) -> None:
        """Solo mueve la camara mirando arriba (para el video); NO toca el mapa."""
        indices = self.get_parameter("indices_munyeca").value
        eje = self.get_parameter("eje_optico_camara").value
        q_arriba = orientar_camara_hacia(configuracion, indices, eje_local=eje)
        self._mover_a(q_arriba)
        self._capturar()
        self._mover_a(configuracion)

    def _es_libre(self, configuracion: np.ndarray) -> bool:
        densidad = self.get_parameter("puntos_colision").value
        distancia = self.get_parameter("distancia_segura").value
        z_piso = self.get_parameter("z_piso_brazo").value
        puntos = puntos_brazo(configuracion, densidad)
        # Restricción de piso: ningún punto del brazo por debajo de la plataforma.
        if any(punto[2] < z_piso for punto in puntos):
            return False
        return all(punto_libre(punto, self._mapa, distancia) for punto in puntos)

    def _ejecutar(self, handle):
        """Corre el ascenso (guiado o reactivo) y deja disponible la config alcanzada."""
        self._xy_tubo = matriz_efector(self._config_actual)[:2, 3]   # eje vertical inicial
        if self.get_parameter("usar_mapa_real").value:
            self._mapa = self._leer_mapa_real()
            escaneo = (self._escanear_visual
                       if self.get_parameter("escaneo_visual").value else (lambda c: None))
        else:
            self._mapa = MapaOcupacion(self.get_parameter("resolucion_mapa").value)
            escaneo = self._escanear
            self._escanear(self._config_actual.copy())
        self.get_logger().info(
            f"DIAG mapa: {self._mapa.cantidad_ocupados()} voxeles | "
            f"inicio_libre={self._es_libre(self._config_actual)} | "
            f"altura_inicial={altura_efector(self._config_actual):.3f} m")
        # Limita el giro de la base (joint1) para que no se vaya a un extremo.
        limites = LIMITES_ARTICULARES.copy()
        rango1 = self.get_parameter("rango_joint1").value
        limites[0] = [self._config_actual[0] - rango1, self._config_actual[0] + rango1]

        altura_objetivo = self.get_parameter("altura_objetivo").value
        indices_ascenso = self.get_parameter("indices_ascenso").value
        banda_altura = self.get_parameter("banda_altura").value

        if self.get_parameter("modo").value == "guiado":
            # Ascenso vertical guiado: sube recto; solo llama al RRT* para rodear.
            def planificar_fallback(config):
                ruta, _ = planificar_ascenso(
                    config, limites, self._es_libre, altura_efector,
                    altura_objetivo,
                    tolerancia=self.get_parameter("tolerancia").value,
                    paso=self.get_parameter("paso_cerca").value,
                    max_iteraciones=self.get_parameter("max_iteraciones_rrt").value,
                    indices=indices_ascenso,
                    penalizacion=self._desviacion_efector,
                    peso_penalizacion=self.get_parameter("peso_horizontal").value,
                    banda_altura=banda_altura)
                return ruta

            config_final, reaccion = ascenso_vertical_guiado(
                self._config_actual.copy(), indices_ascenso, limites,
                self._posicion_efector, self._es_libre, altura_objetivo,
                tolerancia=self.get_parameter("tolerancia").value,
                dz=self.get_parameter("dz_guiado").value,
                muestras=self.get_parameter("muestras_guiado").value,
                paso=self.get_parameter("paso_guiado").value,
                max_ciclos=self.get_parameter("max_ciclos").value,
                mover=self._mover_a, escanear=escaneo,
                planificar_fallback=planificar_fallback)
        else:
            config_final, reaccion, _ = ejecutar_ascenso_reactivo(
                self._config_actual.copy(), limites,
                altura_objetivo,
                escaneo, self._es_libre, altura_efector,
                tolerancia=self.get_parameter("tolerancia").value,
                max_ciclos=self.get_parameter("max_ciclos").value,
                max_iteraciones_rrt=self.get_parameter("max_iteraciones_rrt").value,
                indices_planeados=indices_ascenso,
                penalizacion=self._desviacion_efector,
                peso_penalizacion=self.get_parameter("peso_horizontal").value,
                distancia_de=self._distancia_a_obstaculos,
                paso_libre=self.get_parameter("paso_libre").value,
                paso_cerca=self.get_parameter("paso_cerca").value,
                umbral_libre=self.get_parameter("umbral_libre").value,
                epsilon_progreso=self.get_parameter("epsilon_progreso").value,
                paciencia=self.get_parameter("paciencia").value,
                banda_altura=banda_altura,
                mover=self._mover_a,
                max_pasos_avance=self.get_parameter("max_pasos_avance").value)

        self._mover_a(config_final)
        self._config_alcanzada = config_final
        exito = reaccion is Reaccion.COMPLETADO
        if exito:
            handle.succeed()
        else:
            handle.abort()
        self.get_logger().info(
            f"Posicionamiento: {reaccion.name}, altura efector="
            f"{altura_efector(config_final):.3f} m")
        return PosicionarBrazo.Result(exito=exito, config_final=config_final.tolist())


def main(args=None) -> None:
    rclpy.init(args=args)
    nodo = NodoPosicionamientoBrazo()
    ejecutor = MultiThreadedExecutor()
    ejecutor.add_node(nodo)
    try:
        ejecutor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
