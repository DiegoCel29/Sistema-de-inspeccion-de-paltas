"""Máquina de estados de la operación autónoma general (Cap. 4, pura, sin ROS)."""

from __future__ import annotations

from enum import Enum, auto


class Estado(Enum):
    """Estados del flujo general del sistema de inspección."""
    INICIALIZACION = auto()
    POSICIONAMIENTO_INICIAL = auto()   # homing
    ESPERA_SENAL = auto()
    ELEVACION = auto()
    POSICIONAMIENTO_BRAZO = auto()
    INSPECCION = auto()
    RETORNO_SEGURO = auto()
    EVALUAR_PARADAS = auto()
    EVALUAR_ARBOLES = auto()
    CONSOLIDACION = auto()
    PARADA_SEGURA = auto()
    FIN = auto()


class Evento(Enum):
    """Eventos que disparan las transiciones."""
    INIT_OK = auto()
    HOMING_OK = auto()
    SENAL_INICIO = auto()
    ELEVACION_OK = auto()
    BRAZO_OK = auto()
    BRAZO_INVIABLE = auto()
    INSPECCION_OK = auto()
    RETORNO_OK = auto()
    QUEDAN_PARADAS = auto()
    PARADAS_COMPLETAS = auto()
    QUEDAN_ARBOLES = auto()
    ARBOLES_COMPLETOS = auto()
    CONSOLIDADO = auto()
    FALLA_CRITICA = auto()
    RESET = auto()


# Tabla de transiciones válidas (estado, evento) -> nuevo estado.
_TRANSICIONES = {
    (Estado.INICIALIZACION, Evento.INIT_OK): Estado.POSICIONAMIENTO_INICIAL,
    (Estado.POSICIONAMIENTO_INICIAL, Evento.HOMING_OK): Estado.ESPERA_SENAL,
    (Estado.ESPERA_SENAL, Evento.SENAL_INICIO): Estado.ELEVACION,
    (Estado.ELEVACION, Evento.ELEVACION_OK): Estado.POSICIONAMIENTO_BRAZO,
    (Estado.POSICIONAMIENTO_BRAZO, Evento.BRAZO_OK): Estado.INSPECCION,
    (Estado.POSICIONAMIENTO_BRAZO, Evento.BRAZO_INVIABLE): Estado.RETORNO_SEGURO,
    (Estado.INSPECCION, Evento.INSPECCION_OK): Estado.RETORNO_SEGURO,
    (Estado.RETORNO_SEGURO, Evento.RETORNO_OK): Estado.EVALUAR_PARADAS,
    (Estado.EVALUAR_PARADAS, Evento.QUEDAN_PARADAS): Estado.ELEVACION,
    (Estado.EVALUAR_PARADAS, Evento.PARADAS_COMPLETAS): Estado.EVALUAR_ARBOLES,
    (Estado.EVALUAR_ARBOLES, Evento.QUEDAN_ARBOLES): Estado.ELEVACION,
    (Estado.EVALUAR_ARBOLES, Evento.ARBOLES_COMPLETOS): Estado.CONSOLIDACION,
    (Estado.CONSOLIDACION, Evento.CONSOLIDADO): Estado.FIN,
    (Estado.PARADA_SEGURA, Evento.RESET): Estado.INICIALIZACION,
}


def siguiente_estado(estado: Estado, evento: Evento) -> Estado:
    """Devuelve el nuevo estado. FALLA_CRITICA fuerza la parada segura desde cualquier estado.

    Si la transición no es válida, el estado permanece sin cambios.
    """
    if evento is Evento.FALLA_CRITICA:
        return Estado.PARADA_SEGURA
    return _TRANSICIONES.get((estado, evento), estado)
