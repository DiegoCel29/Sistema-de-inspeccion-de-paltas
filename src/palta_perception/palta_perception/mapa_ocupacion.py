"""Mapa de ocupación por vóxeles (equivalente ligero a OctoMap), con consultas vectorizadas."""

from __future__ import annotations

from typing import Iterable, Optional, Set, Tuple

import numpy as np


class MapaOcupacion:
    """Rejilla de vóxeles que integra nubes de puntos y consulta ocupación (NumPy)."""

    def __init__(self, resolucion: float = 0.02):
        self._resolucion = resolucion
        self._ocupados: Set[Tuple[int, int, int]] = set()
        self._centros: Optional[np.ndarray] = None     # caché de centros (N,3)

    @property
    def resolucion(self) -> float:
        return self._resolucion

    def _indice_voxel(self, punto: np.ndarray) -> Tuple[int, int, int]:
        return tuple(np.floor(np.asarray(punto) / self._resolucion).astype(int))

    def _centros_array(self) -> np.ndarray:
        """Centros de los vóxeles ocupados (cacheado; se reconstruye al cambiar el mapa)."""
        if self._centros is None:
            if self._ocupados:
                self._centros = (np.array(list(self._ocupados), dtype=float) + 0.5) * self._resolucion
            else:
                self._centros = np.zeros((0, 3))
        return self._centros

    def integrar_nube(self, puntos: Iterable[np.ndarray]) -> None:
        """Marca como ocupados los vóxeles que contienen los puntos dados."""
        for punto in puntos:
            self._ocupados.add(self._indice_voxel(punto))
        self._centros = None     # invalida la caché

    def cantidad_ocupados(self) -> int:
        return len(self._ocupados)

    def esta_ocupado(self, punto: np.ndarray) -> bool:
        return self._indice_voxel(punto) in self._ocupados

    def hay_ocupado_cerca(self, punto, radio: float) -> bool:
        """True si hay un vóxel ocupado a <= 'radio' del punto (vectorizado)."""
        centros = self._centros_array()
        if len(centros) == 0:
            return False
        distancias2 = np.sum((centros - np.asarray(punto, dtype=float)) ** 2, axis=1)
        return bool(np.any(distancias2 <= radio * radio))

    def distancia_a_ocupado(self, punto: np.ndarray) -> float:
        """Distancia al vóxel ocupado más cercano (inf si el mapa está vacío)."""
        centros = self._centros_array()
        if len(centros) == 0:
            return float("inf")
        distancias2 = np.sum((centros - np.asarray(punto, dtype=float)) ** 2, axis=1)
        return float(np.sqrt(np.min(distancias2)))
