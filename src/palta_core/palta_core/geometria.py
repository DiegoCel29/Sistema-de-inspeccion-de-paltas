"""Geometría: retroproyección de píxeles, transformaciones y cinemática directa.

El brazo modelado es un manipulador genérico de 6 GDL tipo UR5 (parámetros DH
estándar de Universal Robots), representativo de los usados en tesis y disponible
de forma realista en CoppeliaSim.
"""

from __future__ import annotations

import math
from typing import List, Tuple

import numpy as np

# Parámetros Denavit-Hartenberg del brazo genérico de 6 GDL (UR5), en m/rad.
# Formato por eje: (offset_theta, d, a, alpha).
PARAMETROS_DH_BRAZO: List[Tuple[float, float, float, float]] = [
    (0.0, 0.089159, 0.00000,  math.pi / 2),
    (0.0, 0.000000, -0.42500, 0.0),
    (0.0, 0.000000, -0.39225, 0.0),
    (0.0, 0.109150, 0.00000,  math.pi / 2),
    (0.0, 0.094650, 0.00000, -math.pi / 2),
    (0.0, 0.082300, 0.00000,  0.0),
]

# Alias de compatibilidad con el código previo.
PARAMETROS_DH_NOVA5 = PARAMETROS_DH_BRAZO


def pixel_a_camara(u: float, v: float, profundidad: float,
                   matriz_intrinseca: np.ndarray) -> np.ndarray:
    """Retroproyecta un píxel (u, v) con su profundidad al marco de la cámara.

    p_cam = profundidad * K^-1 * [u, v, 1]^T
    """
    pixel_homogeneo = np.array([u, v, 1.0])
    return profundidad * (np.linalg.inv(matriz_intrinseca) @ pixel_homogeneo)


def transformar_punto(transformacion: np.ndarray, punto: np.ndarray) -> np.ndarray:
    """Aplica una transformación homogénea 4x4 a un punto 3D."""
    punto_homogeneo = np.append(punto, 1.0)
    return (transformacion @ punto_homogeneo)[:3]


def matriz_dh(theta: float, d: float, a: float, alpha: float) -> np.ndarray:
    """Matriz homogénea 4x4 de un eslabón según la convención Denavit-Hartenberg."""
    cos_t, sin_t = math.cos(theta), math.sin(theta)
    cos_a, sin_a = math.cos(alpha), math.sin(alpha)
    return np.array([
        [cos_t, -sin_t * cos_a,  sin_t * sin_a, a * cos_t],
        [sin_t,  cos_t * cos_a, -cos_t * sin_a, a * sin_t],
        [0.0,    sin_a,          cos_a,         d],
        [0.0,    0.0,            0.0,           1.0],
    ])


def cinematica_directa(configuracion: np.ndarray,
                       parametros_dh=PARAMETROS_DH_BRAZO) -> np.ndarray:
    """Cinemática directa: transformación base -> brida del brazo."""
    transformacion = np.eye(4)
    for angulo, (offset, d, a, alpha) in zip(configuracion, parametros_dh):
        transformacion = transformacion @ matriz_dh(angulo + offset, d, a, alpha)
    return transformacion


def cinematica_directa_eslabones(configuracion: np.ndarray,
                                 parametros_dh=PARAMETROS_DH_BRAZO):
    """Transformaciones acumuladas base->eslabón tras cada articulación."""
    transformacion = np.eye(4)
    transformaciones = []
    for angulo, (offset, d, a, alpha) in zip(configuracion, parametros_dh):
        transformacion = transformacion @ matriz_dh(angulo + offset, d, a, alpha)
        transformaciones.append(transformacion.copy())
    return transformaciones


def _calibracion():
    """Devuelve (ejes, puntos, M_home) si existe calibración POE; si no, None."""
    try:
        from .calibracion_ur5 import EJES, PUNTOS, M_HOME
        return (np.array(EJES, float), np.array(PUNTOS, float), np.array(M_HOME, float))
    except Exception:   # noqa: BLE001
        return None


def altura_efector(configuracion: np.ndarray, parametros_dh=PARAMETROS_DH_BRAZO) -> float:
    """Altura (Z) del efector respecto a la base (POE calibrado si está disponible)."""
    calibracion = _calibracion()
    if calibracion is not None:
        from .kinematica_poe import cinematica_poe
        ejes, puntos, M_home = calibracion
        return float(cinematica_poe(np.asarray(configuracion, float), ejes, puntos, M_home)[2, 3])
    return float(cinematica_directa(configuracion, parametros_dh)[2, 3])


def matriz_efector(configuracion: np.ndarray, parametros_dh=PARAMETROS_DH_BRAZO) -> np.ndarray:
    """Pose 4x4 del efector/cámara (POE calibrado si está disponible, si no DH)."""
    calibracion = _calibracion()
    if calibracion is not None:
        from .kinematica_poe import cinematica_poe
        ejes, puntos, M_home = calibracion
        return cinematica_poe(np.asarray(configuracion, float), ejes, puntos, M_home)
    return cinematica_directa(configuracion, parametros_dh)


def direccion_camara(configuracion: np.ndarray, eje_local=(0.0, 0.0, 1.0)) -> np.ndarray:
    """Eje óptico de la cámara expresado en el mundo (vector unitario)."""
    rotacion = matriz_efector(np.asarray(configuracion, float))[:3, :3]
    direccion = rotacion @ np.asarray(eje_local, float)
    norma = np.linalg.norm(direccion)
    return direccion / norma if norma > 0 else direccion


def origenes_eslabones(configuracion: np.ndarray, parametros_dh=PARAMETROS_DH_BRAZO):
    """Orígenes base->articulaciones->efector (POE calibrado si está disponible)."""
    calibracion = _calibracion()
    if calibracion is not None:
        from .kinematica_poe import cinematica_poe, origenes_poe
        ejes, puntos, M_home = calibracion
        config = np.asarray(configuracion, float)
        efector = cinematica_poe(config, ejes, puntos, M_home)[:3, 3]
        return [np.zeros(3)] + origenes_poe(config, ejes, puntos) + [efector]
    transformaciones = cinematica_directa_eslabones(configuracion, parametros_dh)
    return [np.zeros(3)] + [T[:3, 3] for T in transformaciones]


def T_ref_camara(configuracion: np.ndarray,
                 T_brida_camara: np.ndarray,
                 parametros_dh=PARAMETROS_DH_BRAZO) -> np.ndarray:
    """Transformación marco de referencia (base) -> cámara.

    Combina la cinemática directa con la calibración extrínseca brida-cámara.
    """
    return cinematica_directa(configuracion, parametros_dh) @ T_brida_camara


def distancia_euclidiana(punto_a: np.ndarray, punto_b: np.ndarray) -> float:
    """Distancia euclidiana entre dos puntos 3D."""
    return float(np.linalg.norm(punto_a - punto_b))
