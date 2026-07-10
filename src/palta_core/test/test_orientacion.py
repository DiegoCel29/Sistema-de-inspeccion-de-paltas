"""Tests de la orientación reactiva de la cámara."""

import numpy as np

from palta_core.geometria import direccion_camara
from palta_core.orientacion import orientar_camara_hacia


def _coseno_con_arriba(config):
    return float(direccion_camara(config) @ np.array([0.0, 0.0, 1.0]))


def test_mejora_alineacion_con_arriba():
    inicial = np.array([0.0, -1.2, 1.0, 0.3, 0.5, 0.0])
    ajustada = orientar_camara_hacia(inicial, indices_munyeca=[3, 4])
    # Tras ajustar, la cámara apunta más hacia arriba que antes.
    assert _coseno_con_arriba(ajustada) >= _coseno_con_arriba(inicial)


def test_solo_cambia_las_articulaciones_indicadas():
    inicial = np.array([0.1, -1.0, 0.8, 0.2, 0.4, 0.6])
    ajustada = orientar_camara_hacia(inicial, indices_munyeca=[4, 5])
    # Las articulaciones no indicadas quedan iguales.
    for indice in [0, 1, 2, 3]:
        assert np.isclose(ajustada[indice], inicial[indice])
