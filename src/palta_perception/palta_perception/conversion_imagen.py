"""Conversiones entre buffers de imagen ROS (bytes) y arreglos NumPy (puras)."""

from __future__ import annotations

import numpy as np


def imagen_desde_buffer(datos, alto: int, ancho: int, canales: int = 3) -> np.ndarray:
    """Convierte el buffer de un sensor_msgs/Image (rgb8) a un arreglo (alto, ancho, c)."""
    arreglo = np.frombuffer(bytes(datos), dtype=np.uint8)
    return arreglo.reshape((alto, ancho, canales))


def buffer_desde_imagen(imagen: np.ndarray) -> bytes:
    """Convierte un arreglo de imagen a bytes para el campo data de sensor_msgs/Image."""
    return imagen.astype(np.uint8).tobytes()
