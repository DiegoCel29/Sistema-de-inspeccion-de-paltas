"""Tests de las métricas de desempeño."""

import math

from palta_perception.conteo import (error_absoluto, error_absoluto_medio,
                                      error_porcentual, precision_recall_f1)


def test_precision_recall_f1():
    precision, recall, f1 = precision_recall_f1(8, 2, 2)
    assert math.isclose(precision, 0.8)
    assert math.isclose(recall, 0.8)
    assert math.isclose(f1, 0.8)


def test_errores_de_conteo():
    assert error_absoluto(18, 20) == 2
    assert math.isclose(error_porcentual(18, 20), 10.0)


def test_mae():
    assert math.isclose(error_absoluto_medio([18, 22], [20, 20]), 2.0)
