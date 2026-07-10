"""Tests de la asociación de detecciones entre vistas."""

import numpy as np

from palta_core.tipos import RegistroFrutos
from palta_perception.asociacion_vistas import AsociadorVistas


def test_dos_observaciones_cercanas_son_un_fruto():
    registro = RegistroFrutos()
    asociador = AsociadorVistas(radio_asociacion=0.05)
    assert asociador.integrar(registro, np.array([0.0, 0.0, 0.5])) is True
    assert asociador.integrar(registro, np.array([0.02, 0.0, 0.5])) is False
    assert registro.conteo == 1


def test_dos_observaciones_lejanas_son_dos_frutos():
    registro = RegistroFrutos()
    asociador = AsociadorVistas(radio_asociacion=0.05)
    asociador.integrar(registro, np.array([0.0, 0.0, 0.5]))
    asociador.integrar(registro, np.array([0.3, 0.0, 0.5]))
    assert registro.conteo == 2


def test_integrar_lote_cuenta_nuevos():
    registro = RegistroFrutos()
    asociador = AsociadorVistas(0.05)
    posiciones = [np.array([0.0, 0.0, 0.5]),
                  np.array([0.01, 0.0, 0.5]),   # duplicado del primero
                  np.array([0.5, 0.0, 0.5])]
    assert asociador.integrar_lote(registro, posiciones) == 2
