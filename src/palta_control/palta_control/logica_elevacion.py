"""Lógica de control de la elevación vertical (pura, sin ROS)."""

from __future__ import annotations

from typing import Tuple

from palta_core.control_math import objetivo_alcanzado, proporcional_saturado


def _saturar(valor: float, limite: float) -> float:
    """Satura un valor al intervalo simétrico [-limite, limite]."""
    return max(-limite, min(valor, limite))


def calcular_comando_pwm(altura_referencia: float,
                         altura_actuador_1: float,
                         altura_actuador_2: float,
                         ganancia_kp: float,
                         ganancia_ksync: float,
                         pwm_maximo: float) -> Tuple[float, float]:
    """Calcula (PWM1, PWM2) para ascender manteniendo ambos actuadores sincronizados.

    PWM_base = sat(Kp * (h_ref - h_media))
    e_sync   = h_act1 - h_act2
    PWM1 = sat(PWM_base - Ksync*e_sync),  PWM2 = sat(PWM_base + Ksync*e_sync)

    NOTA: el signo de la corrección se invierte respecto a la fórmula del Cap. 4
    (PWM1 = base + Ksync*e_sync), que es realimentación positiva e inestable: con
    este signo el actuador adelantado se frena y el rezagado se acelera (estable).
    """
    altura_media = (altura_actuador_1 + altura_actuador_2) / 2.0
    error = altura_referencia - altura_media
    pwm_base = proporcional_saturado(error, ganancia_kp, pwm_maximo)

    error_sincronia = altura_actuador_1 - altura_actuador_2
    correccion = ganancia_ksync * error_sincronia
    return (_saturar(pwm_base - correccion, pwm_maximo),
            _saturar(pwm_base + correccion, pwm_maximo))


def elevacion_completa(altura_referencia: float, altura_plataforma: float,
                       tolerancia: float) -> bool:
    """Criterio de éxito de la elevación: |h_ref - h_plat| <= eps_h."""
    return objetivo_alcanzado(altura_referencia, altura_plataforma, tolerancia)
