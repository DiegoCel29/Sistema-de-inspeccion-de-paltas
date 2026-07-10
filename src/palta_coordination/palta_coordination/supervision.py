"""Lógica de la capa de supervisión transversal (Cap. 4, pura, sin ROS)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class Verdicto(Enum):
    """Resultado de la evaluación de supervisión sobre una transición."""
    PERMITIR = auto()
    BLOQUEAR = auto()
    PARADA_SEGURA = auto()


@dataclass(frozen=True)
class Condiciones:
    """Señales supervisadas (tabla de condiciones del Cap. 4)."""
    ok_init: bool = False     # módulos disponibles
    ok_home: bool = False     # referencia de posición alcanzada
    ok_pos: bool = False      # altura de plataforma dentro de tolerancia
    ok_pose: bool = False     # brazo en la pose deseada
    ok_cap: bool = False      # imagen RGB-D adquirida
    ok_proc: bool = False     # procesamiento sin errores
    ok_reg: bool = False      # resultados registrados
    cmd_stop: bool = False    # parada manual
    error: bool = False       # falla crítica


def hay_falla_critica(condiciones: Condiciones) -> bool:
    """True si se solicitó parada manual o existe una falla crítica."""
    return condiciones.cmd_stop or condiciones.error


def evaluar_supervision(condiciones: Condiciones,
                        condicion_etapa: bool) -> Verdicto:
    """Decide si una transición puede proceder.

    Una falla crítica obliga PARADA_SEGURA; en caso contrario, se permite solo
    si la condición de habilitación de la etapa actual se cumple.
    """
    if hay_falla_critica(condiciones):
        return Verdicto.PARADA_SEGURA
    return Verdicto.PERMITIR if condicion_etapa else Verdicto.BLOQUEAR
