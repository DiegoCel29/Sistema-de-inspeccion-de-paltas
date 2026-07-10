"""Tests de cinemática por eslabones y altura del efector."""

import numpy as np

from palta_core import geometria


def test_eslabones_coincide_con_fk_final():
    q = np.array([0.1, -0.5, 0.3, 0.2, 0.4, 0.0])
    transformaciones = geometria.cinematica_directa_eslabones(q)
    assert len(transformaciones) == 6
    assert np.allclose(transformaciones[-1], geometria.cinematica_directa(q))


def test_altura_efector():
    q = np.zeros(6)
    assert np.isclose(geometria.altura_efector(q),
                      geometria.cinematica_directa(q)[2, 3])
