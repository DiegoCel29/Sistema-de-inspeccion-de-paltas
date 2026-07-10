"""Tests del planificador de misión."""

from palta_coordination.maquina_estados import Evento
from palta_coordination.planificador_mision import (PlanificadorMision,
                                                    orden_inspeccion)


def test_orden_inspeccion():
    orden = orden_inspeccion(2, 3)
    assert orden == [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)]
    assert len(orden) == 6


def test_progreso_de_paradas():
    plan = PlanificadorMision(numero_arboles=2, paradas_por_arbol=3)
    # Tras 2 paradas aún quedan; tras la tercera, no.
    plan.completar_parada()
    assert plan.evento_paradas() is Evento.QUEDAN_PARADAS
    plan.completar_parada()
    assert plan.evento_paradas() is Evento.QUEDAN_PARADAS
    plan.completar_parada()
    assert plan.evento_paradas() is Evento.PARADAS_COMPLETAS


def test_progreso_de_arboles():
    plan = PlanificadorMision(numero_arboles=2, paradas_por_arbol=1)
    assert plan.evento_arboles() is Evento.QUEDAN_ARBOLES
    plan.avanzar_arbol()
    assert plan.evento_arboles() is Evento.ARBOLES_COMPLETOS
    assert plan.arbol_actual == 1 and plan.parada_actual == 0
