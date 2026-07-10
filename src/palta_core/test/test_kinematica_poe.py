"""Tests de la cinemática por producto de exponenciales (POE)."""

import math

import numpy as np

from palta_core.kinematica_poe import cinematica_poe, origenes_poe


def test_identidad_en_cero():
    ejes = [[0.0, 0.0, 1.0]]
    puntos = [[1.0, 0.0, 0.0]]
    T = cinematica_poe([0.0], ejes, puntos, np.eye(4))
    assert np.allclose(T, np.eye(4))


def test_rotacion_90_sobre_z():
    ejes = [[0.0, 0.0, 1.0]]
    puntos = [[0.0, 0.0, 0.0]]
    M = np.eye(4)
    M[:3, 3] = [1.0, 0.0, 0.0]            # efector en +x
    T = cinematica_poe([math.pi / 2], ejes, puntos, M)
    assert np.allclose(T[:3, 3], [0.0, 1.0, 0.0], atol=1e-9)   # gira a +y


def test_origenes_en_cero_coinciden_con_puntos():
    ejes = [[0.0, 0.0, 1.0], [0.0, 1.0, 0.0]]
    puntos = [[0.0, 0.0, 0.0], [0.5, 0.0, 0.0]]
    origenes = origenes_poe([0.0, 0.0], ejes, puntos)
    assert np.allclose(origenes[0], [0.0, 0.0, 0.0])
    assert np.allclose(origenes[1], [0.5, 0.0, 0.0])
