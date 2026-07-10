"""Tests del preprocesamiento y del detector stub."""

import numpy as np

from palta_core.tipos import Deteccion
from palta_perception.detector import DetectorStub, preprocesar


def test_preprocesar_forma_y_rango():
    imagen = (np.random.rand(480, 640, 3) * 255).astype(np.uint8)
    salida = preprocesar(imagen, tamano=(640, 640))
    assert salida.shape == (640, 640, 3)
    assert salida.min() >= 0.0 and salida.max() <= 1.0


def test_detector_stub_devuelve_predefinidas():
    esperadas = [Deteccion(100, 120, 30, 40, 0, 0.9)]
    detector = DetectorStub(esperadas)
    assert detector.detectar(np.zeros((10, 10, 3))) == esperadas
