"""Publica una imagen de archivo (p. ej. descargada de internet) en el tópico.

El nodo detector espera en /percepcion/imagen_entrada y procesa al recibirla.

Uso:
    python publicar_imagen.py palta.jpg
    python publicar_imagen.py palta.jpg --repetir 2.0   # republica cada 2 s
"""

from __future__ import annotations

import argparse

import numpy as np
import rclpy
from PIL import Image as ImagenPIL
from rclpy.node import Node
from sensor_msgs.msg import Image

TOPICO = "/percepcion/imagen_entrada"


class PublicadorImagen(Node):
    """Lee una imagen del disco y la publica como sensor_msgs/Image (rgb8)."""

    def __init__(self, ruta_imagen: str, periodo: float):
        super().__init__("publicador_imagen")
        self._arreglo = np.asarray(ImagenPIL.open(ruta_imagen).convert("RGB"))
        self._pub = self.create_publisher(Image, TOPICO, 1)
        if periodo > 0.0:
            self.create_timer(periodo, self._publicar)
        else:
            self._publicar()
        self.get_logger().info(f"Publicando {ruta_imagen} en {TOPICO}")

    def _publicar(self) -> None:
        alto, ancho = self._arreglo.shape[:2]
        mensaje = Image()
        mensaje.header.stamp = self.get_clock().now().to_msg()
        mensaje.height, mensaje.width = alto, ancho
        mensaje.encoding = "rgb8"
        mensaje.is_bigendian = 0
        mensaje.step = ancho * 3
        mensaje.data = self._arreglo.astype(np.uint8).tobytes()
        self._pub.publish(mensaje)


def main(args=None) -> None:
    analizador = argparse.ArgumentParser(description="Publicador de imágenes")
    analizador.add_argument("imagen", help="ruta a la imagen (jpg/png)")
    analizador.add_argument("--repetir", type=float, default=0.0,
                            help="periodo de republicación en s (0 = una vez)")
    parametros, _ = analizador.parse_known_args()

    rclpy.init(args=args)
    nodo = PublicadorImagen(parametros.imagen, parametros.repetir)
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
