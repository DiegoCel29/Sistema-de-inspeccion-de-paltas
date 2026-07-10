"""Nodo de la secuencia de inspección: servidor de la acción EjecutarInspeccion.

Espera imágenes en /percepcion/imagen_entrada (RGB), ejecuta el detector y cuenta
los frutos asociando las observaciones entre poses. La profundidad se toma como
un valor sintético configurable (en sim real se sustituye por /camera/depth).
"""

from __future__ import annotations

import numpy as np
import rclpy
from rclpy.action import ActionServer
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from sensor_msgs.msg import Image

from palta_interfaces.action import EjecutarInspeccion

from palta_core.geometria import T_ref_camara, transformar_punto
from palta_core.poses import poses_inspeccion
from palta_core.tipos import RegistroFrutos
from palta_perception.asociacion_vistas import AsociadorVistas
from palta_perception.buffer_imagen import BufferImagen
from palta_perception.conversion_imagen import imagen_desde_buffer
from palta_perception.detector import DetectorStub, DetectorYolo
from palta_perception.validacion_espacial import validar_detecciones
from .logica_inspeccion import ejecutar_inspeccion

TOPICO_IMAGEN = "/percepcion/imagen_entrada"


class NodoSecuenciaInspeccion(Node):
    """Recorre las poses, espera la imagen de cada una, detecta y cuenta frutos."""

    def __init__(self):
        super().__init__("nodo_secuencia_inspeccion")
        self.declare_parameter("ruta_pesos", "")
        self.declare_parameter("dispositivo", "cpu")
        self.declare_parameter("confianza_minima", 0.25)
        self.declare_parameter("profundidad_minima", 0.15)
        self.declare_parameter("profundidad_maxima", 3.0)
        self.declare_parameter("profundidad_sintetica", 0.45)
        self.declare_parameter("radio_asociacion", 0.05)
        self.declare_parameter("tiempo_espera_imagen", 30.0)
        # Intrínsecos de la cámara (fx, fy, cx, cy).
        self.declare_parameter("intrinsecos", [550.0, 550.0, 320.0, 240.0])

        self._detector = self._construir_detector()
        self._buffer = BufferImagen()
        self._profundidad = None
        self.create_subscription(Image, TOPICO_IMAGEN, self._al_recibir_imagen, 1)
        self._servidor = ActionServer(self, EjecutarInspeccion, "ejecutar_inspeccion",
                                      self._ejecutar)
        self.get_logger().info("Servidor de inspección listo (espera imágenes).")

    def _construir_detector(self):
        ruta = self.get_parameter("ruta_pesos").value
        if ruta:
            return DetectorYolo(ruta, umbral_confianza=self.get_parameter("confianza_minima").value,
                                dispositivo=self.get_parameter("dispositivo").value)
        self.get_logger().warn("Sin 'ruta_pesos': se usa detector stub (no detecta).")
        return DetectorStub([])

    def _matriz_intrinseca(self) -> np.ndarray:
        fx, fy, cx, cy = self.get_parameter("intrinsecos").value
        return np.array([[fx, 0.0, cx], [0.0, fy, cy], [0.0, 0.0, 1.0]])

    def _al_recibir_imagen(self, mensaje: Image) -> None:
        imagen = imagen_desde_buffer(mensaje.data, mensaje.height, mensaje.width)
        self._buffer.actualizar(imagen)

    def _ejecutar(self, handle):
        """Ejecuta la inspección completa de un árbol y devuelve el conteo."""
        asociador = AsociadorVistas(self.get_parameter("radio_asociacion").value)
        registro = RegistroFrutos()
        intrinseca = self._matriz_intrinseca()
        tiempo_espera = self.get_parameter("tiempo_espera_imagen").value
        prof_sintetica = self.get_parameter("profundidad_sintetica").value

        def capturar(pose):
            # Espera (bloqueante) a recibir una imagen antes de procesar.
            self._buffer.reiniciar()
            imagen = self._buffer.esperar(tiempo_espera)
            if imagen is None:
                return []
            alto, ancho = imagen.shape[:2]
            self._profundidad = np.full((alto, ancho), prof_sintetica, dtype=float)
            return self._detector.detectar(imagen)

        def validar(detecciones):
            if self._profundidad is None:
                return []
            return validar_detecciones(
                detecciones, self._profundidad, intrinseca,
                self.get_parameter("confianza_minima").value,
                self.get_parameter("profundidad_minima").value,
                self.get_parameter("profundidad_maxima").value)

        def transformar(pose, posicion_camara):
            transformacion = T_ref_camara(np.array(pose.articulaciones), np.eye(4))
            return transformar_punto(transformacion, posicion_camara)

        conteo = ejecutar_inspeccion(poses_inspeccion(), capturar, validar,
                                     transformar, asociador, registro)
        handle.succeed()
        return EjecutarInspeccion.Result(conteo_final=conteo)


def main(args=None) -> None:
    rclpy.init(args=args)
    nodo = NodoSecuenciaInspeccion()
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
