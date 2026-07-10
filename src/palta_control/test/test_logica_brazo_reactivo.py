"""Tests de la lógica de decisión del posicionamiento reactivo."""

from palta_control.logica_brazo_reactivo import (Reaccion, debe_detenerse,
                                                 decidir_reaccion)


def test_completado_si_altura_alcanzada():
    assert decidir_reaccion(True, False, True) is Reaccion.COMPLETADO


def test_avanzar_si_hay_ruta():
    assert decidir_reaccion(False, True, False) is Reaccion.AVANZAR


def test_retroceder_si_sin_ruta_pero_hubo_avance():
    assert decidir_reaccion(False, False, True) is Reaccion.RETROCEDER


def test_inviable_si_sin_ruta_desde_inicio():
    assert decidir_reaccion(False, False, False) is Reaccion.INVIABLE


def test_debe_detenerse():
    assert debe_detenerse(0.03, 0.05)
    assert not debe_detenerse(0.10, 0.05)
