"""Tests de geometría: retroproyección, transformaciones y cinemática."""

import math

import numpy as np

from palta_core import geometria


def test_pixel_a_camara_centro():
    # Con el píxel en el centro óptico, x e y de cámara deben ser 0 y z = profundidad.
    K = np.array([[600.0, 0.0, 320.0],
                  [0.0, 600.0, 240.0],
                  [0.0, 0.0, 1.0]])
    p_cam = geometria.pixel_a_camara(320.0, 240.0, 0.45, K)
    assert np.allclose(p_cam, [0.0, 0.0, 0.45])


def test_pixel_a_camara_desplazado():
    # Un píxel a la derecha del centro produce x positivo.
    K = np.array([[600.0, 0.0, 320.0],
                  [0.0, 600.0, 240.0],
                  [0.0, 0.0, 1.0]])
    p_cam = geometria.pixel_a_camara(620.0, 240.0, 1.0, K)
    assert p_cam[0] > 0.0 and math.isclose(p_cam[2], 1.0)


def test_transformar_punto_traslacion():
    T = np.eye(4)
    T[:3, 3] = [1.0, 2.0, 3.0]
    resultado = geometria.transformar_punto(T, np.array([0.0, 0.0, 0.0]))
    assert np.allclose(resultado, [1.0, 2.0, 3.0])


def test_cinematica_directa_es_homogenea():
    # La FK debe entregar una matriz homogénea válida (última fila [0,0,0,1]).
    q = np.zeros(6)
    T = geometria.cinematica_directa(q)
    assert T.shape == (4, 4)
    assert np.allclose(T[3, :], [0.0, 0.0, 0.0, 1.0])
    # La submatriz de rotación debe ser ortonormal.
    R = T[:3, :3]
    assert np.allclose(R @ R.T, np.eye(3), atol=1e-9)


def test_distancia_euclidiana():
    a = np.array([0.0, 0.0, 0.0])
    b = np.array([3.0, 4.0, 0.0])
    assert math.isclose(geometria.distancia_euclidiana(a, b), 5.0)
