"""Tests del planificador RRT*."""

import numpy as np

from palta_planning.rrt_estrella import rrt_estrella

LIMITES = np.array([[-1.0, 1.0], [-1.0, 1.0]])


def test_encuentra_ruta_en_espacio_libre():
    ruta = rrt_estrella(np.array([-0.9, -0.9]), np.array([0.9, 0.9]),
                        LIMITES, es_libre=lambda q: True, semilla=1)
    assert ruta is not None
    assert np.allclose(ruta[0], [-0.9, -0.9])
    assert np.allclose(ruta[-1], [0.9, 0.9])


def test_sin_ruta_si_todo_esta_bloqueado():
    ruta = rrt_estrella(np.array([-0.9, -0.9]), np.array([0.9, 0.9]),
                        LIMITES, es_libre=lambda q: False,
                        max_iteraciones=200, semilla=1)
    assert ruta is None


def test_rodea_obstaculo_con_abertura():
    # Muro vertical en x in [-0.1, 0.1] con abertura en y > 0.5: hay paso por arriba.
    def es_libre(q):
        return not (-0.1 <= q[0] <= 0.1 and q[1] <= 0.5)
    ruta = rrt_estrella(np.array([-0.8, 0.0]), np.array([0.8, 0.0]),
                        LIMITES, es_libre, max_iteraciones=8000, semilla=2)
    assert ruta is not None
    assert all(es_libre(q) for q in ruta)
