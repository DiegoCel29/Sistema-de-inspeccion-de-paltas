"""Odometría de la plataforma: decodificación Hall en cuadratura y altura."""

from __future__ import annotations

from typing import Tuple

# Transiciones válidas de la secuencia de cuadratura (estado = (A<<1)|B).
# Secuencia adelante: 00 -> 01 -> 11 -> 10 -> 00.
_INCREMENTOS = {
    (0, 1): +1, (1, 3): +1, (3, 2): +1, (2, 0): +1,   # avance
    (0, 2): -1, (2, 3): -1, (3, 1): -1, (1, 0): -1,   # retroceso
}


def decodificar_cuadratura(canal_a: int, canal_b: int,
                           estado_previo: int) -> Tuple[int, int]:
    """Decodifica un paso de los canales Hall A/B.

    Devuelve (incremento, nuevo_estado), con incremento en {-1, 0, +1}.
    """
    estado_actual = (canal_a << 1) | canal_b
    incremento = _INCREMENTOS.get((estado_previo, estado_actual), 0)
    return incremento, estado_actual


def altura_desde_hall(pulsos_netos: int, factor_pulso: float) -> float:
    """Convierte el conteo neto de pulsos a altura: h_plat = pulsos_netos * factor_pulso."""
    return pulsos_netos * factor_pulso
