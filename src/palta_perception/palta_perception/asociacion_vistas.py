"""Asociación de detecciones entre vistas para evitar conteos duplicados."""

from __future__ import annotations

from typing import List

import numpy as np

from palta_core.geometria import distancia_euclidiana
from palta_core.tipos import Fruto, RegistroFrutos


class AsociadorVistas:
    """Integra observaciones 3D de distintas poses en un registro único por árbol."""

    def __init__(self, radio_asociacion: float = 0.05):
        self._radio_asociacion = radio_asociacion   # r_asoc [m]

    def integrar(self, registro: RegistroFrutos, posicion_ref: np.ndarray) -> bool:
        """Asocia o agrega una observación. Devuelve True si es un fruto nuevo.

        Si la distancia al fruto más cercano <= r_asoc, promedia su posición;
        en caso contrario, agrega un nuevo fruto al registro.
        """
        indice_cercano, distancia_cercana = self._fruto_mas_cercano(registro, posicion_ref)
        if indice_cercano is not None and distancia_cercana <= self._radio_asociacion:
            existente = registro.frutos[indice_cercano].posicion_ref
            registro.frutos[indice_cercano] = Fruto((existente + posicion_ref) / 2.0)
            return False
        registro.frutos.append(Fruto(np.array(posicion_ref, dtype=float)))
        return True

    def integrar_lote(self, registro: RegistroFrutos,
                      posiciones_ref: List[np.ndarray]) -> int:
        """Integra varias observaciones y devuelve cuántos frutos nuevos se agregaron."""
        return sum(self.integrar(registro, posicion) for posicion in posiciones_ref)

    def _fruto_mas_cercano(self, registro: RegistroFrutos, posicion_ref: np.ndarray):
        """Índice y distancia del fruto registrado más cercano (None si vacío)."""
        if not registro.frutos:
            return None, float("inf")
        distancias = [distancia_euclidiana(posicion_ref, f.posicion_ref)
                      for f in registro.frutos]
        indice = int(np.argmin(distancias))
        return indice, distancias[indice]
