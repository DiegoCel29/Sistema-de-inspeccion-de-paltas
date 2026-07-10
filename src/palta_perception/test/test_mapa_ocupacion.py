"""Tests del mapa de ocupación por vóxeles."""

import numpy as np

from palta_perception.mapa_ocupacion import MapaOcupacion


def test_integrar_y_consultar_ocupacion():
    mapa = MapaOcupacion(resolucion=0.02)
    mapa.integrar_nube([np.array([0.10, 0.10, 0.10])])
    assert mapa.esta_ocupado(np.array([0.105, 0.105, 0.105]))
    assert not mapa.esta_ocupado(np.array([0.50, 0.50, 0.50]))


def test_distancia_a_ocupado():
    mapa = MapaOcupacion(resolucion=0.02)
    assert mapa.distancia_a_ocupado(np.array([0.0, 0.0, 0.0])) == float("inf")
    mapa.integrar_nube([np.array([1.0, 0.0, 0.0])])
    assert mapa.distancia_a_ocupado(np.array([0.0, 0.0, 0.0])) > 0.9
