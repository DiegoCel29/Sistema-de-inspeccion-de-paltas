"""Construcción del mapa de ocupación a partir de obstáculos geométricos (cilindros).

Permite dar al planeador conocimiento EXACTO de las ramas (leídas de la escena),
en lugar de depender de la percepción por cámara.
"""

from __future__ import annotations

from typing import List

import numpy as np

from .mapa_ocupacion import MapaOcupacion


def voxeles_cilindro(centro, eje, largo: float, radio: float,
                     resolucion: float) -> List[np.ndarray]:
    """Muestrea la superficie y el eje de un cilindro como puntos 3D."""
    eje = np.asarray(eje, dtype=float)
    eje = eje / np.linalg.norm(eje)
    centro = np.asarray(centro, dtype=float)
    # Dos vectores perpendiculares al eje.
    auxiliar = np.array([1.0, 0.0, 0.0]) if abs(eje[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
    u = np.cross(eje, auxiliar); u /= np.linalg.norm(u)
    v = np.cross(eje, u)

    pasos_largo = max(2, int(largo / resolucion))
    pasos_angulo = max(6, int(2 * np.pi * radio / resolucion))
    puntos: List[np.ndarray] = []
    for longitud in np.linspace(-largo / 2.0, largo / 2.0, pasos_largo):
        centro_l = centro + longitud * eje
        puntos.append(centro_l)                                  # eje
        for angulo in np.linspace(0.0, 2 * np.pi, pasos_angulo, endpoint=False):
            puntos.append(centro_l + radio * (np.cos(angulo) * u + np.sin(angulo) * v))
    return puntos


def mapa_desde_cilindros(cilindros, resolucion: float) -> MapaOcupacion:
    """Crea un MapaOcupacion ocupado con los cilindros dados.

    cilindros: lista de dicts {'centro', 'eje', 'largo', 'radio'}.
    """
    mapa = MapaOcupacion(resolucion)
    for cilindro in cilindros:
        mapa.integrar_nube(voxeles_cilindro(
            cilindro["centro"], cilindro["eje"], cilindro["largo"],
            cilindro["radio"], resolucion))
    return mapa
