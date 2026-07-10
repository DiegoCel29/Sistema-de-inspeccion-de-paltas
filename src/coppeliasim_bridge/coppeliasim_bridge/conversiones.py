"""Conversiones puras entre datos de CoppeliaSim y formatos de ROS/NumPy."""

from __future__ import annotations

import math

import numpy as np


def intrinsics_desde_angulo(ancho: int, alto: int,
                            angulo_perspectiva: float) -> np.ndarray:
    """Matriz intrínseca K a partir del ángulo de perspectiva del sensor.

    En CoppeliaSim el ángulo de perspectiva aplica al lado mayor de la imagen.
    Se asume píxel cuadrado: fx = fy.
    """
    lado_mayor = max(ancho, alto)
    distancia_focal = (lado_mayor / 2.0) / math.tan(angulo_perspectiva / 2.0)
    return np.array([
        [distancia_focal, 0.0,            ancho / 2.0],
        [0.0,             distancia_focal, alto / 2.0],
        [0.0,             0.0,            1.0],
    ])


def imagen_rgb_desde_buffer(buffer, ancho: int, alto: int) -> np.ndarray:
    """Convierte el buffer RGB de CoppeliaSim a una imagen (alto, ancho, 3) uint8.

    CoppeliaSim entrega las filas desde abajo; se invierte verticalmente.
    """
    datos = np.asarray(bytearray(buffer), dtype=np.uint8)
    imagen = datos.reshape((alto, ancho, 3))
    return np.flipud(imagen)


def profundidad_metrica(buffer, ancho: int, alto: int,
                        distancia_cercana: float,
                        distancia_lejana: float) -> np.ndarray:
    """Convierte el buffer de profundidad normalizado [0,1] a metros (alto, ancho).

    metros = cercana + valor * (lejana - cercana); se invierte verticalmente.
    """
    if isinstance(buffer, (bytes, bytearray)):
        datos = np.frombuffer(bytes(buffer), dtype=np.float32)
    else:
        datos = np.asarray(buffer, dtype=np.float32)
    datos = datos.reshape((alto, ancho))
    metrico = distancia_cercana + datos * (distancia_lejana - distancia_cercana)
    return np.flipud(metrico).astype(np.float32)


def pwm_a_velocidad(pwm: float, pwm_maximo: float,
                    velocidad_maxima: float) -> float:
    """Mapea una señal PWM (±pwm_maximo) a velocidad del actuador (m/s)."""
    fraccion = max(-1.0, min(pwm / pwm_maximo, 1.0))
    return fraccion * velocidad_maxima
