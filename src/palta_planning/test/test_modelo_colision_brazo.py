"""Tests del modelo de colisión del brazo."""

import numpy as np

from palta_core.geometria import cinematica_directa
from palta_planning.modelo_colision_brazo import puntos_brazo


def test_cantidad_de_puntos():
    puntos = puntos_brazo(np.zeros(6), puntos_por_eslabon=3)
    assert len(puntos) == 6 * 3        # 6 eslabones x 3 puntos


def test_ultimo_punto_es_el_efector():
    q = np.array([0.2, -0.4, 0.3, 0.1, 0.5, 0.0])
    puntos = puntos_brazo(q, puntos_por_eslabon=2)
    efector = cinematica_directa(q)[:3, 3]
    assert np.allclose(puntos[-1], efector)
