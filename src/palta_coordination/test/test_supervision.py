"""Tests de la lógica de supervisión."""

from palta_coordination.supervision import (Condiciones, Verdicto,
                                            evaluar_supervision, hay_falla_critica)


def test_parada_segura_por_stop_o_error():
    assert hay_falla_critica(Condiciones(cmd_stop=True))
    assert hay_falla_critica(Condiciones(error=True))
    assert not hay_falla_critica(Condiciones(ok_init=True))


def test_permitir_si_condicion_cumplida():
    assert evaluar_supervision(Condiciones(ok_init=True), True) is Verdicto.PERMITIR


def test_bloquear_si_condicion_no_cumplida():
    assert evaluar_supervision(Condiciones(ok_init=True), False) is Verdicto.BLOQUEAR


def test_falla_tiene_prioridad_sobre_condicion():
    assert evaluar_supervision(Condiciones(error=True), True) is Verdicto.PARADA_SEGURA
