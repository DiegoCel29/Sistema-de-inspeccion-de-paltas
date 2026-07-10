"""Métricas de desempeño del detector y del conteo por árbol."""

from __future__ import annotations

from typing import List, Tuple


def precision_recall_f1(verdaderos_positivos: int, falsos_positivos: int,
                        falsos_negativos: int) -> Tuple[float, float, float]:
    """Calcula precisión, recall y F1 a partir de los conteos de coincidencias."""
    precision = _division_segura(verdaderos_positivos,
                                 verdaderos_positivos + falsos_positivos)
    recall = _division_segura(verdaderos_positivos,
                              verdaderos_positivos + falsos_negativos)
    f1 = _division_segura(2 * precision * recall, precision + recall)
    return precision, recall, f1


def error_absoluto(conteo_estimado: int, conteo_referencia: int) -> int:
    """Error absoluto del conteo en un árbol."""
    return abs(conteo_estimado - conteo_referencia)


def error_porcentual(conteo_estimado: int, conteo_referencia: int) -> float:
    """Error porcentual del conteo respecto a la referencia."""
    return 100.0 * _division_segura(abs(conteo_estimado - conteo_referencia),
                                    conteo_referencia)


def error_absoluto_medio(conteos_estimados: List[int],
                         conteos_referencia: List[int]) -> float:
    """Error absoluto medio (MAE) sobre el conjunto de árboles inspeccionados."""
    errores = [abs(e - r) for e, r in zip(conteos_estimados, conteos_referencia)]
    return _division_segura(sum(errores), len(errores))


def _division_segura(numerador: float, denominador: float) -> float:
    """División que devuelve 0.0 cuando el denominador es 0."""
    return numerador / denominador if denominador else 0.0
