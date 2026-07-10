"""Tests de la orquestación de la secuencia de inspección."""

from dataclasses import dataclass

import numpy as np

from palta_core.tipos import ConfiguracionArticular, RegistroFrutos
from palta_control.logica_inspeccion import (ejecutar_inspeccion,
                                             logica_homing_completa)
from palta_perception.asociacion_vistas import AsociadorVistas


@dataclass
class _Valida:
    posicion_camara: np.ndarray


def test_mismo_fruto_en_dos_poses_cuenta_uno():
    poses = [ConfiguracionArticular((0,)*6), ConfiguracionArticular((0,)*6)]
    # Cada pose "detecta" algo; validar entrega una posición en cámara fija.
    capturar = lambda pose: [object()]
    validar = lambda dets: [_Valida(np.array([0.0, 0.0, 0.5]))]
    # transformar lleva ambas observaciones al mismo punto del árbol.
    transformar = lambda pose, p_cam: np.array([1.0, 1.0, 1.0])
    conteo = ejecutar_inspeccion(poses, capturar, validar, transformar,
                                 AsociadorVistas(0.05), RegistroFrutos())
    assert conteo == 1


def test_frutos_distintos_cuentan_dos():
    poses = [ConfiguracionArticular((0,)*6), ConfiguracionArticular((0,)*6)]
    capturar = lambda pose: [object()]
    secuencia = iter([np.array([0.0, 0.0, 0.5]), np.array([1.0, 0.0, 0.5])])
    validar = lambda dets: [_Valida(next(secuencia))]
    transformar = lambda pose, p_cam: p_cam   # ya en marco del árbol
    conteo = ejecutar_inspeccion(poses, capturar, validar, transformar,
                                 AsociadorVistas(0.05), RegistroFrutos())
    assert conteo == 2


def test_homing_completo():
    assert logica_homing_completa(True, True)
    assert not logica_homing_completa(True, False)
    assert not logica_homing_completa(False, True)
