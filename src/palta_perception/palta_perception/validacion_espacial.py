"""Validación espacial: descarta detecciones por confianza o profundidad inválida."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

import numpy as np

from palta_core.geometria import pixel_a_camara
from palta_core.tipos import Deteccion


@dataclass(frozen=True)
class DeteccionValidada:
    """Detección que superó la validación, con su posición 3D en la cámara."""
    deteccion: Deteccion
    posicion_camara: np.ndarray   # vector (3,) en metros


def profundidad_en_caja(mapa_profundidad: np.ndarray, deteccion: Deteccion) -> float:
    """Profundidad (m) en el píxel central de la caja delimitadora."""
    columna = int(round(deteccion.centro_x))
    fila = int(round(deteccion.centro_y))
    return float(mapa_profundidad[fila, columna])


def validar_detecciones(detecciones: List[Deteccion],
                        mapa_profundidad: np.ndarray,
                        matriz_intrinseca: np.ndarray,
                        confianza_minima: float,
                        profundidad_minima: float,
                        profundidad_maxima: float) -> List[DeteccionValidada]:
    """Filtra por p_j >= p_min y d_min <= z_j <= d_max, y estima la posición 3D."""
    validadas: List[DeteccionValidada] = []
    for deteccion in detecciones:
        if deteccion.confianza < confianza_minima:
            continue
        profundidad = profundidad_en_caja(mapa_profundidad, deteccion)
        if not (profundidad_minima <= profundidad <= profundidad_maxima):
            continue
        posicion = pixel_a_camara(deteccion.centro_x, deteccion.centro_y,
                                  profundidad, matriz_intrinseca)
        validadas.append(DeteccionValidada(deteccion, posicion))
    return validadas
