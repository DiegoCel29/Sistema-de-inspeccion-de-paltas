"""Tests de DetectorYolo y de la conversión de resultados (con modelo simulado)."""

from types import SimpleNamespace

import numpy as np

from palta_perception.detector import (DetectorYolo, convertir_resultados_yolo)


def _caja_falsa(x1, y1, x2, y2, clase, confianza):
    """Imita un objeto Box de ultralytics usando arreglos numpy."""
    return SimpleNamespace(
        xyxy=np.array([[x1, y1, x2, y2]], dtype=float),
        cls=np.array([clase], dtype=float),
        conf=np.array([confianza], dtype=float),
    )


def _resultados_falsos(cajas):
    """Imita la lista que devuelve YOLO.predict(...)."""
    return [SimpleNamespace(boxes=cajas)]


class _ModeloFalso:
    """Modelo simulado que registra la llamada y devuelve cajas fijas."""

    def __init__(self, cajas):
        self._cajas = cajas
        self.ultima_llamada = None

    def predict(self, imagen, **kwargs):
        self.ultima_llamada = kwargs
        return _resultados_falsos(self._cajas)


def test_conversion_calcula_centro_y_tamano():
    cajas = [_caja_falsa(100, 100, 140, 180, 0, 0.9)]
    detecciones = convertir_resultados_yolo(_resultados_falsos(cajas))
    assert len(detecciones) == 1
    det = detecciones[0]
    assert det.centro_x == 120.0 and det.centro_y == 140.0
    assert det.ancho == 40.0 and det.alto == 80.0
    assert det.clase == 0 and abs(det.confianza - 0.9) < 1e-6


def test_conversion_sin_cajas():
    assert convertir_resultados_yolo(_resultados_falsos([])) == []


def test_detector_yolo_usa_parametros_y_convierte():
    cajas = [_caja_falsa(0, 0, 20, 20, 0, 0.7)]
    modelo = _ModeloFalso(cajas)
    detector = DetectorYolo(ruta_pesos="dummy.pt", umbral_confianza=0.3,
                            dispositivo="cpu", clases=(0,), modelo=modelo)
    detecciones = detector.detectar(np.zeros((32, 32, 3), dtype=np.uint8))
    assert len(detecciones) == 1
    # Verifica que los parámetros se pasaron a predict().
    assert modelo.ultima_llamada["conf"] == 0.3
    assert modelo.ultima_llamada["classes"] == [0]
    assert modelo.ultima_llamada["device"] == "cpu"


def test_unifica_dos_clases_en_una():
    # El modelo entrega clase 0 (Apto) y clase 1 (No_Apto); deben salir todas como 0.
    cajas = [_caja_falsa(0, 0, 10, 10, 0, 0.8),
             _caja_falsa(5, 5, 20, 20, 1, 0.7)]
    modelo = _ModeloFalso(cajas)
    detector = DetectorYolo(ruta_pesos="dummy.pt", clases=None,
                            clase_unificada=0, modelo=modelo)
    detecciones = detector.detectar(np.zeros((32, 32, 3), dtype=np.uint8))
    assert len(detecciones) == 2
    assert all(d.clase == 0 for d in detecciones)   # ambas reportadas como 'palta'
    assert modelo.ultima_llamada["classes"] is None  # no filtra clases
