"""Tests de la validación espacial por confianza y profundidad."""

import numpy as np

from palta_core.tipos import Deteccion
from palta_perception.validacion_espacial import validar_detecciones

K = np.array([[600.0, 0.0, 320.0],
              [0.0, 600.0, 240.0],
              [0.0, 0.0, 1.0]])


def _mapa_profundidad(valor):
    return np.full((480, 640), valor, dtype=float)


def test_acepta_deteccion_valida():
    det = Deteccion(320, 240, 20, 20, 0, 0.8)
    validadas = validar_detecciones([det], _mapa_profundidad(0.45), K,
                                    confianza_minima=0.5,
                                    profundidad_minima=0.15,
                                    profundidad_maxima=10.0)
    assert len(validadas) == 1
    assert np.allclose(validadas[0].posicion_camara, [0.0, 0.0, 0.45])


def test_descarta_baja_confianza():
    det = Deteccion(320, 240, 20, 20, 0, 0.2)
    validadas = validar_detecciones([det], _mapa_profundidad(0.45), K,
                                    0.5, 0.15, 10.0)
    assert validadas == []


def test_descarta_profundidad_fuera_de_rango():
    det = Deteccion(320, 240, 20, 20, 0, 0.9)
    validadas = validar_detecciones([det], _mapa_profundidad(12.0), K,
                                    0.5, 0.15, 10.0)
    assert validadas == []
