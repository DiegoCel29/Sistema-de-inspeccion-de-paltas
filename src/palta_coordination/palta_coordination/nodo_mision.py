"""Nodo de misión: coordina la FSM general con los servidores de acción.

Recorre la plantación según el planificador, invocando las acciones Elevar,
PosicionarBrazo y EjecutarInspeccion, con cada transición habilitada por la
supervisión. La transición de estados usa 'maquina_estados' (lógica pura).
"""

from __future__ import annotations

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from palta_interfaces.action import EjecutarInspeccion, Elevar, PosicionarBrazo

from .maquina_estados import Estado, Evento, siguiente_estado
from .planificador_mision import PlanificadorMision


class NodoMision(Node):
    """Orquestador de alto nivel de la operación autónoma."""

    def __init__(self):
        super().__init__("nodo_mision")
        self.declare_parameter("numero_arboles", 4)
        self.declare_parameter("paradas_por_arbol", 3)
        self.declare_parameter("altura_referencia", 0.60)
        self.declare_parameter("altura_objetivo_brazo", 0.40)

        self._planificador = PlanificadorMision(
            self.get_parameter("numero_arboles").value,
            self.get_parameter("paradas_por_arbol").value)
        self._estado = Estado.INICIALIZACION
        self._conteo_total = 0

        self._cliente_elevar = ActionClient(self, Elevar, "elevar")
        self._cliente_brazo = ActionClient(self, PosicionarBrazo, "posicionar_brazo")
        self._cliente_inspeccion = ActionClient(self, EjecutarInspeccion, "ejecutar_inspeccion")

    # ------------------------------------------------------------- utilidades
    def _transicionar(self, evento: Evento) -> None:
        """Aplica la transición y registra el cambio de estado."""
        anterior = self._estado
        self._estado = siguiente_estado(self._estado, evento)
        self.get_logger().info(f"{anterior.name} --{evento.name}--> {self._estado.name}")

    def _enviar_y_esperar(self, cliente: ActionClient, objetivo):
        """Envía un objetivo de acción y espera el resultado (bloqueante)."""
        cliente.wait_for_server()
        futuro_objetivo = cliente.send_goal_async(objetivo)
        rclpy.spin_until_future_complete(self, futuro_objetivo)
        handle = futuro_objetivo.result()
        futuro_resultado = handle.get_result_async()
        rclpy.spin_until_future_complete(self, futuro_resultado)
        return futuro_resultado.result().result

    # ------------------------------------------------------------- secuencia
    def ejecutar_mision(self) -> int:
        """Ejecuta la misión completa y devuelve el conteo total de frutos."""
        self._transicionar(Evento.INIT_OK)
        self._transicionar(Evento.HOMING_OK)
        self._transicionar(Evento.SENAL_INICIO)

        while self._estado is not Estado.CONSOLIDACION:
            if self._estado is Estado.ELEVACION:
                self._elevar()
            elif self._estado is Estado.POSICIONAMIENTO_BRAZO:
                self._posicionar_brazo()
            elif self._estado is Estado.INSPECCION:
                self._inspeccionar()
            elif self._estado is Estado.RETORNO_SEGURO:
                self._retornar_y_evaluar()

        self._transicionar(Evento.CONSOLIDADO)
        self.get_logger().info(f"Misión finalizada. Frutos totales: {self._conteo_total}")
        return self._conteo_total

    def _elevar(self) -> None:
        objetivo = Elevar.Goal(altura_referencia=self.get_parameter("altura_referencia").value)
        resultado = self._enviar_y_esperar(self._cliente_elevar, objetivo)
        self._transicionar(Evento.ELEVACION_OK if resultado.alcanzado else Evento.FALLA_CRITICA)

    def _posicionar_brazo(self) -> None:
        objetivo = PosicionarBrazo.Goal(
            altura_objetivo=self.get_parameter("altura_objetivo_brazo").value)
        resultado = self._enviar_y_esperar(self._cliente_brazo, objetivo)
        self._transicionar(Evento.BRAZO_OK if resultado.exito else Evento.BRAZO_INVIABLE)

    def _inspeccionar(self) -> None:
        objetivo = EjecutarInspeccion.Goal(id_arbol=self._planificador.arbol_actual)
        resultado = self._enviar_y_esperar(self._cliente_inspeccion, objetivo)
        self._conteo_total += resultado.conteo_final
        self._transicionar(Evento.INSPECCION_OK)

    def _retornar_y_evaluar(self) -> None:
        """Cierra la parada actual y decide si quedan paradas o árboles."""
        self._transicionar(Evento.RETORNO_OK)            # -> EVALUAR_PARADAS
        self._planificador.completar_parada()
        self._transicionar(self._planificador.evento_paradas())
        if self._estado is Estado.EVALUAR_ARBOLES:
            evento_arboles = self._planificador.evento_arboles()
            if evento_arboles is Evento.QUEDAN_ARBOLES:
                self._planificador.avanzar_arbol()
            self._transicionar(evento_arboles)


def main(args=None) -> None:
    rclpy.init(args=args)
    nodo = NodoMision()
    try:
        nodo.ejecutar_mision()
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
