"""Tests del RRT* de ascenso (hacia mayor altura del efector)."""

import numpy as np

from palta_planning.rrt_estrella import planificar_ascenso

LIMITES = np.array([[-1.0, 1.0], [-1.0, 1.0]])

# Altura "del efector" de juguete: suma de las dos coordenadas (máx = 2.0).
def altura_de(q):
    return float(q[0] + q[1])


def test_asciende_en_espacio_libre():
    ruta, mejor = planificar_ascenso(np.array([-0.9, -0.9]), LIMITES,
                                     es_libre=lambda q: True,
                                     altura_de=altura_de,
                                     altura_objetivo=1.6, semilla=1)
    assert mejor >= 1.4                    # se acerca al máximo (2.0), dentro de banda
    assert np.allclose(ruta[0], [-0.9, -0.9])   # la ruta parte del inicio


def test_sin_progreso_si_todo_bloqueado():
    inicio = np.array([-0.9, -0.9])
    ruta, mejor = planificar_ascenso(inicio, LIMITES,
                                     es_libre=lambda q: False,
                                     altura_de=altura_de,
                                     altura_objetivo=1.6,
                                     max_iteraciones=200, semilla=1)
    assert len(ruta) == 1                  # solo el nodo inicial
    assert np.isclose(mejor, altura_de(inicio))


def test_respeta_obstaculo():
    # Bloquea la zona alta (q0+q1 > 1.0): no debe superar esa altura.
    def es_libre(q):
        return (q[0] + q[1]) <= 1.0
    ruta, mejor = planificar_ascenso(np.array([-0.9, -0.9]), LIMITES,
                                     es_libre, altura_de,
                                     altura_objetivo=1.8,
                                     max_iteraciones=2000, semilla=2)
    assert mejor <= 1.0 + 1e-6


def test_solo_mueve_las_articulaciones_indicadas():
    # Con indices=[0], la coordenada 1 debe quedarse fija (no se planea sobre ella).
    inicio = np.array([-0.9, -0.5])
    ruta, _ = planificar_ascenso(inicio, LIMITES, es_libre=lambda q: True,
                                 altura_de=altura_de, altura_objetivo=0.4,
                                 max_iteraciones=300, semilla=1, indices=[0])
    assert all(np.isclose(q[1], -0.5) for q in ruta)   # joint 1 nunca cambia


def test_penalizacion_mantiene_eje():
    # z = q[0] (altura); penalización = |q[1]| (desvío lateral). El peso debe
    # mantener q[1] cerca de 0 mientras sube q[0].
    inicio = np.array([-0.9, 0.0])
    ruta, _ = planificar_ascenso(inicio, LIMITES, es_libre=lambda q: True,
                                 altura_de=lambda q: q[0], altura_objetivo=2.0,
                                 max_iteraciones=600, semilla=1,
                                 penalizacion=lambda q: abs(q[1]), peso_penalizacion=5.0)
    assert ruta[-1][0] > inicio[0]          # subió
    assert abs(ruta[-1][1]) < 0.35          # se mantuvo cerca del eje
