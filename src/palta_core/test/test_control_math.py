"""Tests de las primitivas de control de elevación."""

import math

from palta_core import control_math


def test_proporcional_dentro_de_rango():
    assert math.isclose(control_math.proporcional_saturado(2.0, 3.0, 100.0), 6.0)


def test_proporcional_satura():
    assert control_math.proporcional_saturado(100.0, 3.0, 12.0) == 12.0
    assert control_math.proporcional_saturado(-100.0, 3.0, 12.0) == -12.0


def test_correccion_sincronia_simetrica():
    du1, du2 = control_math.correccion_sincronia(0.10, 0.08, 5.0)
    assert math.isclose(du1, 0.1) and math.isclose(du2, -0.1)


def test_correccion_sincronia_nula():
    du1, du2 = control_math.correccion_sincronia(0.10, 0.10, 5.0)
    assert du1 == 0.0 and du2 == 0.0


def test_objetivo_alcanzado():
    assert control_math.objetivo_alcanzado(0.600, 0.597, 0.005)
    assert not control_math.objetivo_alcanzado(0.600, 0.590, 0.005)
