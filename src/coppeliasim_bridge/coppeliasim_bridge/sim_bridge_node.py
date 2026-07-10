"""Nodo puente ROS 2 <-> CoppeliaSim (modo libre/asincrono).

La plataforma de elevacion es una forma estatica que el puente mueve en Z,
integrando la velocidad del comando PWM (con tope en la carrera). La camara se
desacopla: timer aparte a baja frecuencia y/o servicio /camera/capturar.
"""

from __future__ import annotations

import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CameraInfo, Image, JointState
from std_msgs.msg import Bool, Float64MultiArray
from std_srvs.srv import Trigger

from palta_interfaces.msg import EstadoTijera

from . import conversiones
from .cliente_coppelia import ClienteCoppelia

RUTAS_ARTICULACIONES_BRAZO = [f"/brazo/joint{i}" for i in range(1, 7)]
RUTA_PLATAFORMA = "/plataforma"
RUTA_CAMARA = "/brazo/camara_rgbd"
NOMBRES_ARTICULACIONES = [f"articulacion_{i}" for i in range(1, 7)]
EPS_FIN_CARRERA = 1e-3


class PuenteCoppelia(Node):
    """Sincroniza la escena de CoppeliaSim con los topics de ROS 2."""

    def __init__(self):
        super().__init__("puente_coppelia")
        self.declare_parameter("host", "localhost")
        self.declare_parameter("puerto", 23000)
        self.declare_parameter("frecuencia_hz", 30.0)
        self.declare_parameter("frecuencia_camara_hz", 2.0)
        self.declare_parameter("factor_pulso", 0.0005)
        self.declare_parameter("pwm_maximo", 255.0)
        self.declare_parameter("velocidad_maxima", 0.012)     # m/s del actuador
        self.declare_parameter("carrera", 0.60)               # recorrido vertical [m]
        self.declare_parameter("distancia_cercana", 0.05)
        self.declare_parameter("distancia_lejana", 10.0)
        self.declare_parameter("rutas_articulaciones", RUTAS_ARTICULACIONES_BRAZO)
        self.declare_parameter("ruta_plataforma", RUTA_PLATAFORMA)
        self.declare_parameter("ruta_brazo_base", "/brazo")
        self.declare_parameter("offset_montaje", 0.02)   # cara superior de la plataforma
        self.declare_parameter("ruta_camara", RUTA_CAMARA)

        host = self.get_parameter("host").value
        puerto = self.get_parameter("puerto").value
        frecuencia = self.get_parameter("frecuencia_hz").value
        self._dt = 1.0 / frecuencia
        self._factor_pulso = self.get_parameter("factor_pulso").value
        self._pwm_maximo = self.get_parameter("pwm_maximo").value
        self._velocidad_maxima = self.get_parameter("velocidad_maxima").value
        self._carrera = self.get_parameter("carrera").value
        self._cercana = self.get_parameter("distancia_cercana").value
        self._lejana = self.get_parameter("distancia_lejana").value

        self._cliente = ClienteCoppelia(host, puerto)
        self._handles_brazo = self._obtener_lista(
            self.get_parameter("rutas_articulaciones").value, "brazo")
        self._handle_plataforma = self._obtener_uno(
            self.get_parameter("ruta_plataforma").value, "plataforma")
        self._handle_brazo_base = self._obtener_uno(
            self.get_parameter("ruta_brazo_base").value, "brazo_base")
        self._offset_montaje = self.get_parameter("offset_montaje").value
        self._handle_camara = self._obtener_uno(
            self.get_parameter("ruta_camara").value, "camara")

        # Estado de la plataforma.
        self._velocidad_tijera = 0.0
        self._pos_plataforma = None
        self._z_reposo = 0.0
        if self._handle_plataforma is not None:
            self._pos_plataforma = list(
                self._cliente.leer_posicion_objeto(self._handle_plataforma))
            self._z_reposo = self._pos_plataforma[2]

        self._cliente.iniciar()   # modo libre/asincrono (sin stepping)

        self._pub_articulaciones = self.create_publisher(JointState, "/arm/joint_states", 10)
        self._pub_tijera = self.create_publisher(EstadoTijera, "/lift/estado", 10)
        self._pub_rgb = self.create_publisher(Image, "/camera/rgb", 1)
        self._pub_profundidad = self.create_publisher(Image, "/camera/depth", 1)
        self._pub_info_camara = self.create_publisher(CameraInfo, "/camera/camera_info", 1)

        self.create_subscription(JointState, "/arm/joint_cmd", self._al_recibir_cmd_brazo, 10)
        self.create_subscription(Float64MultiArray, "/lift/cmd_pwm", self._al_recibir_cmd_pwm, 10)
        self.create_subscription(Bool, "/led/cmd", self._al_recibir_cmd_led, 10)
        self.create_service(Trigger, "/camera/capturar", self._servicio_capturar)

        self.create_timer(self._dt, self._ciclo)
        frec_cam = self.get_parameter("frecuencia_camara_hz").value
        if self._handle_camara is not None and frec_cam > 0.0:
            self.create_timer(1.0 / frec_cam, self._publicar_camara_seguro)

        self.get_logger().info(
            f"Puente iniciado. brazo={len(self._handles_brazo)} arts, "
            f"tijera={'si' if self._handle_plataforma is not None else 'no'}, "
            f"camara={'si' if self._handle_camara is not None else 'no'} "
            f"(camara {frec_cam} Hz + /camera/capturar).")

    # ---------------------------------------------------- adquisición de handles
    def _obtener_uno(self, ruta, etiqueta):
        try:
            return self._cliente.obtener_handle(ruta)
        except Exception:   # noqa: BLE001
            self.get_logger().warn(f"No se encontró '{ruta}' ({etiqueta}); se omite.")
            return None

    def _obtener_lista(self, rutas, etiqueta):
        handles = []
        for ruta in rutas:
            handle = self._obtener_uno(ruta, etiqueta)
            if handle is None:
                return []
            handles.append(handle)
        return handles

    # ------------------------------------------------------------------ ciclos
    def _ciclo(self) -> None:
        if self._handles_brazo:
            self._publicar_articulaciones()
        if self._handle_plataforma is not None:
            self._actualizar_tijera()

    def _publicar_camara_seguro(self) -> None:
        if self._handle_camara is not None:
            self._publicar_camara()

    def _servicio_capturar(self, peticion, respuesta):
        if self._handle_camara is None:
            respuesta.success = False
            respuesta.message = "No hay camara en la escena."
            return respuesta
        self._publicar_camara()
        respuesta.success = True
        respuesta.message = "Imagen publicada."
        return respuesta

    def _publicar_articulaciones(self) -> None:
        mensaje = JointState()
        mensaje.header.stamp = self.get_clock().now().to_msg()
        mensaje.name = NOMBRES_ARTICULACIONES
        mensaje.position = [self._cliente.leer_posicion_articulacion(h)
                            for h in self._handles_brazo]
        self._pub_articulaciones.publish(mensaje)

    def _actualizar_tijera(self) -> None:
        """Integra la velocidad comandada, mueve la plataforma y publica su estado."""
        x, y, z = self._pos_plataforma
        z = z + self._velocidad_tijera * self._dt
        z = max(self._z_reposo, min(z, self._z_reposo + self._carrera))
        self._pos_plataforma = [x, y, z]
        self._cliente.fijar_posicion_objeto(self._handle_plataforma, self._pos_plataforma)
        # El brazo (base) viaja sobre la cara superior de la plataforma.
        if self._handle_brazo_base is not None:
            self._cliente.fijar_posicion_objeto(
                self._handle_brazo_base, [x, y, z + self._offset_montaje])
        self._publicar_tijera(z - self._z_reposo)

    def _publicar_tijera(self, altura: float) -> None:
        mensaje = EstadoTijera()
        mensaje.altura = altura
        mensaje.altura_actuador_1 = altura
        mensaje.altura_actuador_2 = altura
        mensaje.pulsos_netos = int(round(altura / self._factor_pulso))
        mensaje.fin_carrera_min = altura <= EPS_FIN_CARRERA
        mensaje.fin_carrera_max = altura >= self._carrera - EPS_FIN_CARRERA
        self._pub_tijera.publish(mensaje)

    def _publicar_camara(self) -> None:
        buffer_rgb, resolucion = self._cliente.leer_rgb(self._handle_camara)
        ancho, alto = resolucion
        imagen_rgb = conversiones.imagen_rgb_desde_buffer(buffer_rgb, ancho, alto)
        buffer_prof, _ = self._cliente.leer_profundidad(self._handle_camara)
        profundidad = conversiones.profundidad_metrica(buffer_prof, ancho, alto,
                                                       self._cercana, self._lejana)
        angulo = self._cliente.angulo_perspectiva(self._handle_camara)
        intrinsics = conversiones.intrinsics_desde_angulo(ancho, alto, angulo)
        self._pub_rgb.publish(self._a_imagen_msg(imagen_rgb, "rgb8"))
        self._pub_profundidad.publish(self._a_imagen_msg(profundidad, "32FC1"))
        self._pub_info_camara.publish(self._a_info_camara_msg(intrinsics, ancho, alto))

    # ------------------------------------------------------------- comandos
    def _al_recibir_cmd_brazo(self, mensaje: JointState) -> None:
        for handle, objetivo in zip(self._handles_brazo, mensaje.position):
            self._cliente.fijar_objetivo_posicion(handle, objetivo)

    def _al_recibir_cmd_pwm(self, mensaje: Float64MultiArray) -> None:
        """El promedio de los PWM define la velocidad de la plataforma."""
        if not mensaje.data:
            return
        pwm_promedio = sum(mensaje.data) / len(mensaje.data)
        self._velocidad_tijera = conversiones.pwm_a_velocidad(
            pwm_promedio, self._pwm_maximo, self._velocidad_maxima)

    def _al_recibir_cmd_led(self, mensaje: Bool) -> None:
        self._cliente.sim.setInt32Signal("led", 1 if mensaje.data else 0)

    def cerrar(self) -> None:
        try:
            self._cliente.detener()
        except Exception:   # noqa: BLE001
            pass

    # ------------------------------------------------------------- utilidades
    def _a_imagen_msg(self, arreglo, codificacion: str) -> Image:
        arreglo = np.ascontiguousarray(arreglo)
        mensaje = Image()
        mensaje.header.stamp = self.get_clock().now().to_msg()
        mensaje.header.frame_id = "camara_rgbd"
        mensaje.height, mensaje.width = arreglo.shape[0], arreglo.shape[1]
        mensaje.encoding = codificacion
        mensaje.is_bigendian = 0
        mensaje.step = int(arreglo.strides[0])
        mensaje.data = arreglo.tobytes()
        return mensaje

    def _a_info_camara_msg(self, intrinsics, ancho: int, alto: int) -> CameraInfo:
        mensaje = CameraInfo()
        mensaje.header.stamp = self.get_clock().now().to_msg()
        mensaje.header.frame_id = "camara_rgbd"
        mensaje.width, mensaje.height = ancho, alto
        mensaje.k = intrinsics.flatten().tolist()
        return mensaje


def main(args=None) -> None:
    rclpy.init(args=args)
    nodo = PuenteCoppelia()
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.cerrar()
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
