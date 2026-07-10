"""Tests del mapa de ocupación desde cilindros."""

import numpy as np

from palta_perception.obstaculos import mapa_desde_cilindros, voxeles_cilindro


def test_voxeles_en_superficie():
    # Cilindro vertical (eje z) en el origen, radio 0.05, largo 0.4.
    puntos = voxeles_cilindro([0.0, 0.0, 0.0], [0.0, 0.0, 1.0], 0.4, 0.05, 0.02)
    assert len(puntos) > 0
    radios = [np.hypot(p[0], p[1]) for p in puntos]
    assert max(radios) <= 0.05 + 1e-9            # nada fuera del radio


def test_mapa_marca_el_cilindro():
    cilindros = [{"centro": [0.3, 0.0, 0.5], "eje": [1.0, 0.0, 0.0],
                  "largo": 0.6, "radio": 0.04}]
    mapa = mapa_desde_cilindros(cilindros, 0.02)
    assert mapa.cantidad_ocupados() > 0
    assert mapa.esta_ocupado(np.array([0.3, 0.0, 0.5]))          # centro del cilindro
    assert not mapa.esta_ocupado(np.array([0.3, 0.0, 1.5]))      # lejos
