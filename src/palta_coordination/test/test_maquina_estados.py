"""Tests de la máquina de estados general."""

from palta_coordination.maquina_estados import Estado, Evento, siguiente_estado


def test_flujo_nominal_hasta_inspeccion():
    estado = Estado.INICIALIZACION
    secuencia = [Evento.INIT_OK, Evento.HOMING_OK, Evento.SENAL_INICIO,
                 Evento.ELEVACION_OK, Evento.BRAZO_OK]
    esperado = [Estado.POSICIONAMIENTO_INICIAL, Estado.ESPERA_SENAL, Estado.ELEVACION,
                Estado.POSICIONAMIENTO_BRAZO, Estado.INSPECCION]
    for evento, destino in zip(secuencia, esperado):
        estado = siguiente_estado(estado, evento)
        assert estado is destino


def test_falla_critica_fuerza_parada_segura():
    assert siguiente_estado(Estado.INSPECCION, Evento.FALLA_CRITICA) is Estado.PARADA_SEGURA
    assert siguiente_estado(Estado.ELEVACION, Evento.FALLA_CRITICA) is Estado.PARADA_SEGURA


def test_brazo_inviable_va_a_retorno():
    assert siguiente_estado(Estado.POSICIONAMIENTO_BRAZO,
                            Evento.BRAZO_INVIABLE) is Estado.RETORNO_SEGURO


def test_transicion_invalida_mantiene_estado():
    assert siguiente_estado(Estado.ESPERA_SENAL, Evento.ELEVACION_OK) is Estado.ESPERA_SENAL


def test_reset_desde_parada_segura():
    assert siguiente_estado(Estado.PARADA_SEGURA, Evento.RESET) is Estado.INICIALIZACION


def test_quedan_paradas_vuelve_a_elevacion():
    assert siguiente_estado(Estado.EVALUAR_PARADAS,
                            Evento.QUEDAN_PARADAS) is Estado.ELEVACION
