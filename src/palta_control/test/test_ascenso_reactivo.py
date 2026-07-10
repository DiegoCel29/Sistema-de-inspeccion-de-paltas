"""Test offline del ciclo de ascenso reactivo (con altura/colision sintéticas)."""

import numpy as np

from palta_control.logica_brazo_reactivo import (Reaccion,
                                                 ejecutar_ascenso_reactivo)

LIMITES = np.array([[-1.0, 1.0], [-1.0, 1.0]])

def altura_de(q):
    return float(q[0] + q[1])      # altura "del efector" de juguete (máx 2.0)


def test_alcanza_la_altura_objetivo():
    escaneos = []
    config, reaccion, historial = ejecutar_ascenso_reactivo(
        np.array([-0.9, -0.9]), LIMITES, altura_objetivo=1.6,
        escanear=lambda q: escaneos.append(q),
        es_libre=lambda q: True, altura_de=altura_de,
        max_iteraciones_rrt=400, semilla=1)
    assert reaccion is Reaccion.COMPLETADO
    assert altura_de(config) >= 1.5
    assert len(escaneos) >= 1            # el escaneo se ejecuta cada ciclo
    assert len(historial) >= 2           # hubo al menos un avance


def test_inviable_si_bloqueado_desde_el_inicio():
    config, reaccion, historial = ejecutar_ascenso_reactivo(
        np.array([-0.9, -0.9]), LIMITES, altura_objetivo=1.6,
        escanear=lambda q: None,
        es_libre=lambda q: False, altura_de=altura_de,
        max_ciclos=5, max_iteraciones_rrt=100)
    assert reaccion is Reaccion.INVIABLE


def test_respeta_un_techo_de_obstaculos():
    # El mapa bloquea altura > 1.0: el ascenso no debe superarla.
    def es_libre(q):
        return (q[0] + q[1]) <= 1.0
    config, reaccion, historial = ejecutar_ascenso_reactivo(
        np.array([-0.9, -0.9]), LIMITES, altura_objetivo=1.8,
        escanear=lambda q: None,
        es_libre=es_libre, altura_de=altura_de,
        max_ciclos=8, max_iteraciones_rrt=200, semilla=3)
    assert altura_de(config) <= 1.0 + 1e-6
