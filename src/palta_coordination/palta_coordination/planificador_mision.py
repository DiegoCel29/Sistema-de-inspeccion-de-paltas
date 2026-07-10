"""Planificador de misión: orden de recorrido y progreso por árbol (puro)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

from .maquina_estados import Evento


def orden_inspeccion(numero_arboles: int,
                     paradas_por_arbol: int = 3) -> List[Tuple[int, int]]:
    """Secuencia de pares (índice_árbol, índice_parada) a recorrer."""
    return [(arbol, parada)
            for arbol in range(numero_arboles)
            for parada in range(paradas_por_arbol)]


@dataclass
class PlanificadorMision:
    """Lleva el progreso de la inspección: parada y árbol actuales."""
    numero_arboles: int
    paradas_por_arbol: int = 3
    arbol_actual: int = 0
    parada_actual: int = 0

    def completar_parada(self) -> None:
        """Marca la parada actual como concluida."""
        self.parada_actual += 1

    def quedan_paradas(self) -> bool:
        """True si faltan paradas por inspeccionar en el árbol actual."""
        return self.parada_actual < self.paradas_por_arbol

    def avanzar_arbol(self) -> None:
        """Pasa al siguiente árbol y reinicia el conteo de paradas."""
        self.arbol_actual += 1
        self.parada_actual = 0

    def quedan_arboles(self) -> bool:
        """True si faltan árboles por inspeccionar."""
        return self.arbol_actual + 1 < self.numero_arboles

    def evento_paradas(self) -> Evento:
        """Evento de la FSM según queden o no paradas."""
        return Evento.QUEDAN_PARADAS if self.quedan_paradas() else Evento.PARADAS_COMPLETAS

    def evento_arboles(self) -> Evento:
        """Evento de la FSM según queden o no árboles."""
        return Evento.QUEDAN_ARBOLES if self.quedan_arboles() else Evento.ARBOLES_COMPLETOS
