"""Tests de la lógica de control de elevación."""

from palta_control.logica_elevacion import calcular_comando_pwm, elevacion_completa


def test_ambos_actuadores_suben_si_falta_altura():
    pwm_1, pwm_2 = calcular_comando_pwm(0.60, 0.0, 0.0, 4000.0, 500.0, 255.0)
    assert pwm_1 > 0 and pwm_2 > 0


def test_sincronia_frena_al_actuador_adelantado():
    # Régimen no saturado (error pequeño): el actuador 1 va adelantado (0.30 > 0.20),
    # por lo que su PWM debe ser MENOR que el del actuador 2.
    pwm_1, pwm_2 = calcular_comando_pwm(0.26, 0.30, 0.20, 4000.0, 500.0, 255.0)
    assert pwm_1 < pwm_2


def test_satura_al_maximo():
    pwm_1, pwm_2 = calcular_comando_pwm(10.0, 0.0, 0.0, 4000.0, 500.0, 255.0)
    assert pwm_1 == 255.0 and pwm_2 == 255.0


def test_elevacion_completa():
    assert elevacion_completa(0.600, 0.597, 0.005)
    assert not elevacion_completa(0.600, 0.580, 0.005)
