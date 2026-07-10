"""Orientación reactiva de la muñeca para apuntar la cámara hacia una dirección."""

from __future__ import annotations

from typing import Sequence

import numpy as np

from .geometria import direccion_camara

EJE_Z_MAS = (0.0, 0.0, 1.0)


def orientar_camara_hacia(configuracion: np.ndarray,
                          indices_munyeca: Sequence[int],
                          objetivo=EJE_Z_MAS,
                          eje_local=(0.0, 0.0, 1.0),
                          rango: float = np.pi,
                          pasos: int = 15,
                          iteraciones: int = 3) -> np.ndarray:
    """Ajusta las articulaciones 'indices_munyeca' para apuntar la cámara a 'objetivo'.

    Búsqueda por coordenadas que maximiza el coseno entre el eje óptico de la
    cámara y la dirección objetivo (por defecto +z, hacia arriba). El resto de
    las articulaciones no se tocan.
    """
    config = np.array(configuracion, dtype=float)
    objetivo = np.asarray(objetivo, dtype=float)
    objetivo = objetivo / np.linalg.norm(objetivo)

    def costo(candidata):
        direccion = direccion_camara(candidata, eje_local)
        return -float(direccion @ objetivo)   # minimizar -cos(ángulo)

    mejor = config.copy()
    mejor_costo = costo(mejor)
    paso = rango
    for _ in range(iteraciones):
        for indice in indices_munyeca:
            for valor in mejor[indice] + np.linspace(-paso, paso, pasos):
                candidata = mejor.copy()
                candidata[indice] = valor
                actual = costo(candidata)
                if actual < mejor_costo:
                    mejor_costo, mejor = actual, candidata
        paso /= 3.0
    return mejor
