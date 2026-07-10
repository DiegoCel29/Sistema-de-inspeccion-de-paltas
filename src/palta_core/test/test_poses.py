"""Tests de generación de poses y paradas."""

import math

from palta_core import poses
from palta_core.tipos import ConfiguracionArticular


def test_configuracion_inicial():
    config = poses.configuracion_inicial()
    assert isinstance(config, ConfiguracionArticular)
    assert [round(g, 1) for g in config.a_grados()] == [0.0, -80.0, 150.0, 20.0, 90.0, 0.0]


def test_paradas_arbol_equidistantes():
    assert poses.paradas_arbol(3, 120.0) == [0.0, 120.0, 240.0]


def test_poses_inspeccion_cantidad():
    # 2 niveles x 4 azimuts = 8 poses predefinidas.
    generadas = poses.poses_inspeccion(niveles=2, por_nivel=4)
    assert len(generadas) == 8
    assert all(len(p.articulaciones) == 6 for p in generadas)


def test_poses_inspeccion_barrido_en_ultima_articulacion():
    # El barrido del primer nivel va en joint6 (indice 5): 0, 90, 180, 270.
    generadas = poses.poses_inspeccion(niveles=2, por_nivel=4)
    barridos = [round(p.a_grados()[5], 1) for p in generadas[:4]]
    assert barridos == [0.0, 90.0, 180.0, 270.0]
    # joint1 (base) se mantiene fijo en todas.
    assert all(round(p.a_grados()[0], 1) == 0.0 for p in generadas)
