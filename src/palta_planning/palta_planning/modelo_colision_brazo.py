"""Modelo de colisión del brazo: puntos a lo largo de los eslabones (vía FK/POE)."""

from __future__ import annotations

from typing import List

import numpy as np

from palta_core.geometria import origenes_eslabones


def puntos_brazo(configuracion: np.ndarray,
                 puntos_por_eslabon: int = 3) -> List[np.ndarray]:
    """Puntos 3D que aproximan el cuerpo del brazo para el chequeo de colisión.

    Interpola entre los orígenes base -> articulaciones -> efector (usa la
    cinemática calibrada POE si está disponible).
    """
    origenes = origenes_eslabones(np.asarray(configuracion))
    puntos: List[np.ndarray] = []
    for inicio, fin in zip(origenes[:-1], origenes[1:]):
        for fraccion in np.linspace(0.0, 1.0, puntos_por_eslabon):
            puntos.append(inicio + (fin - inicio) * fraccion)
    return puntos
