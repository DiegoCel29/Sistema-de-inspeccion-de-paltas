"""Conversión de mapas de profundidad a nubes de puntos y al mapa de ocupación."""

from __future__ import annotations

from typing import List

import numpy as np

from palta_core.geometria import pixel_a_camara, transformar_punto

from .mapa_ocupacion import MapaOcupacion


def nube_desde_profundidad(profundidad: np.ndarray, matriz_intrinseca: np.ndarray,
                           submuestreo: int = 8,
                           profundidad_maxima: float = 10.0,
                           profundidad_minima: float = 0.0) -> np.ndarray:
    """Genera puntos 3D (marco de la cámara) desde un mapa de profundidad.

    'submuestreo' salta píxeles para aligerar la nube.
    """
    alto, ancho = profundidad.shape
    puntos: List[np.ndarray] = []
    for fila in range(0, alto, submuestreo):
        for columna in range(0, ancho, submuestreo):
            z = float(profundidad[fila, columna])
            if profundidad_minima < z < profundidad_maxima:
                puntos.append(pixel_a_camara(columna, fila, z, matriz_intrinseca))
    return np.array(puntos) if puntos else np.zeros((0, 3))


def integrar_profundidad_en_mapa(mapa: MapaOcupacion, profundidad: np.ndarray,
                                 matriz_intrinseca: np.ndarray,
                                 T_ref_camara: np.ndarray,
                                 submuestreo: int = 8,
                                 profundidad_maxima: float = 10.0,
                                 z_minimo: float = -1e9,
                                 profundidad_minima: float = 0.0) -> int:
    """Integra un mapa de profundidad en el OctoMap (marco de referencia).

    z_minimo descarta puntos por debajo de esa altura (filtra piso/plataforma).
    Devuelve la cantidad de puntos integrados.
    """
    puntos_camara = nube_desde_profundidad(profundidad, matriz_intrinseca,
                                           submuestreo, profundidad_maxima,
                                           profundidad_minima)
    puntos_ref = [transformar_punto(T_ref_camara, punto) for punto in puntos_camara]
    # Región de interés: descarta puntos por debajo de z_minimo (piso, plataforma, brazo bajo).
    puntos_ref = [punto for punto in puntos_ref if punto[2] >= z_minimo]
    mapa.integrar_nube(puntos_ref)
    return len(puntos_ref)
