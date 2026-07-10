"""Tests de la conversión profundidad -> nube -> ocupación."""

import numpy as np

from palta_perception.mapa_ocupacion import MapaOcupacion
from palta_perception.nube_profundidad import (integrar_profundidad_en_mapa,
                                               nube_desde_profundidad)

K = np.array([[320.0, 0.0, 160.0],
              [0.0, 320.0, 120.0],
              [0.0, 0.0, 1.0]])


def test_nube_genera_puntos_a_la_profundidad_dada():
    prof = np.full((240, 320), 1.0, dtype=np.float32)
    nube = nube_desde_profundidad(prof, K, submuestreo=40)
    assert nube.shape[0] > 0
    assert np.allclose(nube[:, 2], 1.0)            # todos a z = 1.0 m


def test_descarta_profundidad_invalida():
    prof = np.full((240, 320), 0.0, dtype=np.float32)   # 0 = sin medición
    nube = nube_desde_profundidad(prof, K, submuestreo=40)
    assert nube.shape[0] == 0


def test_integra_en_mapa_de_ocupacion():
    prof = np.full((240, 320), 1.0, dtype=np.float32)
    mapa = MapaOcupacion(0.05)
    n = integrar_profundidad_en_mapa(mapa, prof, K, np.eye(4), submuestreo=40)
    assert n > 0
    assert mapa.esta_ocupado(np.array([0.0, 0.0, 1.0]))   # centro óptico -> (0,0,1)


def test_filtro_z_minimo_descarta_puntos_bajos():
    prof = np.full((240, 320), 1.0, dtype=np.float32)
    mapa = MapaOcupacion(0.05)
    # Con z_minimo por encima de la profundidad (1.0), no debe integrar nada.
    n = integrar_profundidad_en_mapa(mapa, prof, K, np.eye(4), submuestreo=40, z_minimo=2.0)
    assert n == 0
