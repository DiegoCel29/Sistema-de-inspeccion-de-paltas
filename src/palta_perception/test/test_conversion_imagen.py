"""Tests de la conversión de imágenes ROS <-> NumPy."""

import numpy as np

from palta_perception.conversion_imagen import (buffer_desde_imagen,
                                                imagen_desde_buffer)


def test_ida_y_vuelta():
    original = np.arange(2 * 3 * 3, dtype=np.uint8).reshape((2, 3, 3))
    datos = buffer_desde_imagen(original)
    recuperada = imagen_desde_buffer(datos, alto=2, ancho=3)
    assert np.array_equal(original, recuperada)


def test_forma_correcta():
    datos = bytes([0] * (4 * 5 * 3))
    imagen = imagen_desde_buffer(datos, alto=4, ancho=5)
    assert imagen.shape == (4, 5, 3)
