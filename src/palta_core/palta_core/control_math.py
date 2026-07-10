"""Primitivas de control de la elevación vertical (proporcional y sincronía)."""

from __future__ import annotations

from typing import Tuple


def proporcional_saturado(error: float, ganancia_kp: float,
                          salida_maxima: float) -> float:
    """Controlador proporcional con saturación simétrica.

    PWM_base = sat(Kp * error, ±salida_maxima)
    """
    salida = ganancia_kp * error
    return max(-salida_maxima, min(salida, salida_maxima))


def correccion_sincronia(altura_actuador_1: float, altura_actuador_2: float,
                         ganancia_ksync: float) -> Tuple[float, float]:
    """Corrección cruzada para sincronizar ambos actuadores.

    e_sync = h_act1 - h_act2  ->  (+Ksync*e_sync, -Ksync*e_sync)
    """
    error_sincronia = altura_actuador_1 - altura_actuador_2
    correccion = ganancia_ksync * error_sincronia
    return correccion, -correccion


def objetivo_alcanzado(referencia: float, medicion: float,
                       tolerancia: float) -> bool:
    """Criterio de éxito: |referencia - medicion| <= tolerancia."""
    return abs(referencia - medicion) <= tolerancia
