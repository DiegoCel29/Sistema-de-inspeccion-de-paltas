"""Tests de la decodificación Hall en cuadratura y conversión a altura."""

from palta_core import odometria


def test_secuencia_avance_acumula_positivo():
    # Secuencia adelante: 00 -> 01 -> 11 -> 10 -> 00 debe sumar +4.
    pasos = [(0, 0), (0, 1), (1, 1), (1, 0), (0, 0)]
    estado = (pasos[0][0] << 1) | pasos[0][1]
    total = 0
    for canal_a, canal_b in pasos[1:]:
        incremento, estado = odometria.decodificar_cuadratura(canal_a, canal_b, estado)
        total += incremento
    assert total == 4


def test_secuencia_retroceso_acumula_negativo():
    # Secuencia inversa: 00 -> 10 -> 11 -> 01 -> 00 debe sumar -4.
    pasos = [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)]
    estado = (pasos[0][0] << 1) | pasos[0][1]
    total = 0
    for canal_a, canal_b in pasos[1:]:
        incremento, estado = odometria.decodificar_cuadratura(canal_a, canal_b, estado)
        total += incremento
    assert total == -4


def test_transicion_invalida_no_cuenta():
    # Salto diagonal 00 -> 11 es inválido y debe dar incremento 0.
    incremento, _ = odometria.decodificar_cuadratura(1, 1, 0)
    assert incremento == 0


def test_altura_desde_hall():
    assert odometria.altura_desde_hall(1000, 0.0005) == 0.5
