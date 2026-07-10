"""Cinemática por producto de exponenciales (POE), calibrable desde el simulador.

Permite que la FK coincida EXACTAMENTE con el robot de la escena (ejes y puntos
de cada articulación leídos del simulador), evitando el desajuste de una tabla DH.
"""

from __future__ import annotations

from typing import List

import numpy as np


def _sombrero(omega: np.ndarray) -> np.ndarray:
    """Matriz antisimétrica [omega]x."""
    return np.array([[0.0, -omega[2], omega[1]],
                     [omega[2], 0.0, -omega[0]],
                     [-omega[1], omega[0], 0.0]])


def exp_tornillo(omega, velocidad, theta: float) -> np.ndarray:
    """Exponencial de un eje helicoidal revoluto (||omega|| = 1)."""
    omega = np.asarray(omega, dtype=float)
    velocidad = np.asarray(velocidad, dtype=float)
    W = _sombrero(omega)
    rotacion = np.eye(3) + np.sin(theta) * W + (1.0 - np.cos(theta)) * (W @ W)
    integral = (np.eye(3) * theta + (1.0 - np.cos(theta)) * W
                + (theta - np.sin(theta)) * (W @ W))
    transformacion = np.eye(4)
    transformacion[:3, :3] = rotacion
    transformacion[:3, 3] = integral @ velocidad
    return transformacion


def cinematica_poe(configuracion, ejes, puntos, M_home) -> np.ndarray:
    """FK por POE: producto de exponenciales aplicado a la pose home del efector."""
    T = np.eye(4)
    for omega, punto, angulo in zip(ejes, puntos, configuracion):
        velocidad = -np.cross(np.asarray(omega, float), np.asarray(punto, float))
        T = T @ exp_tornillo(omega, velocidad, angulo)
    return T @ np.asarray(M_home, dtype=float)


def origenes_poe(configuracion, ejes, puntos) -> List[np.ndarray]:
    """Posiciones de los orígenes de cada articulación a la configuración dada."""
    T = np.eye(4)
    origenes: List[np.ndarray] = []
    for omega, punto, angulo in zip(ejes, puntos, configuracion):
        origenes.append((T @ np.append(np.asarray(punto, float), 1.0))[:3])
        velocidad = -np.cross(np.asarray(omega, float), np.asarray(punto, float))
        T = T @ exp_tornillo(omega, velocidad, angulo)
    return origenes
