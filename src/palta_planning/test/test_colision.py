"""Tests del chequeo de colisión."""

import numpy as np

from palta_perception.mapa_ocupacion import MapaOcupacion
from palta_planning.colision import configuracion_libre, punto_libre


def test_punto_libre_en_mapa_vacio():
    mapa = MapaOcupacion(0.02)
    assert punto_libre(np.array([0.0, 0.0, 0.0]), mapa, distancia_segura=0.05)


def test_punto_ocupado_no_es_libre():
    mapa = MapaOcupacion(0.02)
    mapa.integrar_nube([np.array([0.0, 0.0, 0.0])])
    assert not punto_libre(np.array([0.0, 0.0, 0.0]), mapa, distancia_segura=0.05)


def test_configuracion_libre_usa_modelo():
    mapa = MapaOcupacion(0.02)
    mapa.integrar_nube([np.array([0.0, 0.0, 0.0])])
    # Modelo que coloca un punto del brazo lejos del obstáculo.
    modelo = lambda q: [np.array([1.0, 1.0, 1.0])]
    assert configuracion_libre(np.zeros(2), modelo, mapa, distancia_segura=0.05)
