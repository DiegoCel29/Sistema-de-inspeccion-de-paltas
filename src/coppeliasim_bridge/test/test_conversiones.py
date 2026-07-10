"""Tests de las conversiones puras del puente CoppeliaSim."""

import math

import numpy as np

from coppeliasim_bridge import conversiones


def test_intrinsics_desde_angulo():
    K = conversiones.intrinsics_desde_angulo(640, 480, math.radians(60.0))
    # f = (640/2) / tan(30°) ; centro óptico en (320, 240).
    assert math.isclose(K[0, 0], 320.0 / math.tan(math.radians(30.0)), rel_tol=1e-6)
    assert math.isclose(K[0, 0], K[1, 1])
    assert math.isclose(K[0, 2], 320.0) and math.isclose(K[1, 2], 240.0)


def test_imagen_rgb_invierte_vertical():
    # alto=2, ancho=1: fila inferior (10) primero, superior (20) después.
    buffer = bytes([10, 10, 10, 20, 20, 20])
    imagen = conversiones.imagen_rgb_desde_buffer(buffer, ancho=1, alto=2)
    assert imagen.shape == (2, 1, 3)
    assert imagen[0, 0, 0] == 20   # la fila 0 (arriba) debe ser la superior
    assert imagen[1, 0, 0] == 10


def test_profundidad_metrica():
    # buffer normalizado: 0 -> cercana, 1 -> lejana.
    buffer = [0.0, 1.0]
    profundidad = conversiones.profundidad_metrica(buffer, ancho=1, alto=2,
                                                   distancia_cercana=0.5,
                                                   distancia_lejana=2.5)
    # Tras invertir verticalmente, la fila 0 corresponde al segundo valor (1.0 -> 2.5).
    assert math.isclose(profundidad[0, 0], 2.5)
    assert math.isclose(profundidad[1, 0], 0.5)


def test_pwm_a_velocidad():
    assert math.isclose(conversiones.pwm_a_velocidad(255.0, 255.0, 0.012), 0.012)
    assert math.isclose(conversiones.pwm_a_velocidad(-255.0, 255.0, 0.012), -0.012)
    assert math.isclose(conversiones.pwm_a_velocidad(0.0, 255.0, 0.012), 0.0)
    # Satura por encima del máximo.
    assert math.isclose(conversiones.pwm_a_velocidad(510.0, 255.0, 0.012), 0.012)
