"""Test del ascenso vertical guiado (con efector de juguete)."""

import numpy as np

from palta_control.logica_brazo_reactivo import Reaccion, ascenso_vertical_guiado

LIMITES = np.array([[-2.0, 2.0], [-2.0, 2.0]])


# Efector de juguete: z = q[0], x = q[1] (y = 0). Subir = aumentar q[0]; centrar = q[1] fijo.
def posicion_de(q):
    return np.array([q[1], 0.0, q[0]])


def test_sube_vertical_y_centrado():
    inicio = np.array([0.0, 0.3])
    config, reaccion = ascenso_vertical_guiado(
        inicio, indices=[0, 1], limites=LIMITES,
        posicion_de=posicion_de, es_libre=lambda q: True,
        altura_objetivo=1.5, dz=0.05, muestras=60, paso=0.2, max_ciclos=150)
    assert reaccion is Reaccion.COMPLETADO
    assert posicion_de(config)[2] >= 1.4          # subio hasta ~objetivo
    assert abs(config[1] - 0.3) < 0.15            # se mantuvo centrado en x=0.3


def test_bloqueado_sin_fallback_se_detiene():
    # es_libre siempre False -> no puede moverse -> retorna en el primer ciclo.
    inicio = np.array([0.0, 0.3])
    config, reaccion = ascenso_vertical_guiado(
        inicio, indices=[0, 1], limites=LIMITES,
        posicion_de=posicion_de, es_libre=lambda q: False,
        altura_objetivo=1.5, dz=0.05, muestras=30, paso=0.2, max_ciclos=50)
    assert reaccion is Reaccion.COMPLETADO
    assert np.allclose(config, inicio)            # no avanzo
