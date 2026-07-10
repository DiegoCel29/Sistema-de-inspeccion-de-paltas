"""Nodo detector: espera imágenes en un tópico y publica las detecciones.

Permite alimentar imágenes externas (p. ej. descargadas de internet y publicadas
en /percepcion/imagen_entrada). El nodo no procesa nada hasta recibir una imagen.
"""

from __future__ import annotations

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image

from palta_interfaces.msg import Deteccion as DeteccionMsg
from palta_interfaces.msg import DeteccionArray

from .buffer_imagen import BufferImagen
from .conversion_imagen import imagen_desde_buffer
from .detector import DetectorStub, DetectorYolo

TOPICO_ENTRADA = "/percepcion/imagen_entrada"
TOPICO_SALIDA = "/percepcion/detecciones"


class NodoDetector(Node):
    """Suscribe imágenes, ejecuta el detector y publica las detecciones."""

    def __init__(self):
        super().__init__("nodo_detector")
        self.declare_parameter("ruta_pesos", "")        # vacío -> detector stub
        self.declare_parameter("umbral_confianza", 0.25)
        self.declare_parameter("dispositivo", "cpu")

        self._detector = self._construir_detector()
        self._buffer = BufferImagen()

        self.create_subscription(Image, TOPICO_ENTRADA, self._al_recibir_imagen, 1)
        self._pub_detecciones = self.create_publisher(DeteccionArray, TOPICO_SALIDA, 10)
        self.get_logger().info(f"Esperando imágenes en {TOPICO_ENTRADA} ...")

    def _construir_detector(self):
        """Crea el detector YOLO si hay pesos; en su defecto, un stub vacío."""
        ruta_pesos = self.get_parameter("ruta_pesos").value
        if ruta_pesos:
            return DetectorYolo(
                ruta_pesos,
                umbral_confianza=self.get_parameter("umbral_confianza").value,
                dispositivo=self.get_parameter("dispositivo").value)
        self.get_logger().warn("Sin 'ruta_pesos': se usa detector stub (no detecta).")
        return DetectorStub([])

    def _al_recibir_imagen(self, mensaje: Image) -> None:
        """Convierte la imagen recibida, ejecuta el detector y publica el resultado."""
        imagen = imagen_desde_buffer(mensaje.data, mensaje.height, mensaje.width)
        self._buffer.actualizar(imagen)
        detecciones = self._detector.detectar(imagen)
        self._publicar(detecciones, mensaje.header)
        self.get_logger().info(f"Imagen procesada: {len(detecciones)} detecciones.")

    def _publicar(self, detecciones, encabezado) -> None:
        mensaje = DeteccionArray()
        mensaje.encabezado = encabezado
        mensaje.detecciones = [self._a_msg(d) for d in detecciones]
        self._pub_detecciones.publish(mensaje)

    @staticmethod
    def _a_msg(deteccion) -> DeteccionMsg:
        return DeteccionMsg(
            centro_x=deteccion.centro_x, centro_y=deteccion.centro_y,
            ancho=deteccion.ancho, alto=deteccion.alto,
            clase=deteccion.clase, confianza=deteccion.confianza)


def main(args=None) -> None:
    rclpy.init(args=args)
    nodo = NodoDetector()
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
