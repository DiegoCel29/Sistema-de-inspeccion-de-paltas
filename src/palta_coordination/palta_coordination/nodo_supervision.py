"""Nodo de supervisión: agrega condiciones y publica el veredicto / parada segura."""

from __future__ import annotations

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String

from palta_interfaces.msg import EstadoTijera

from .supervision import Condiciones, Verdicto, hay_falla_critica


class NodoSupervision(Node):
    """Capa transversal: vigila condiciones de seguridad y disponibilidad."""

    def __init__(self):
        super().__init__("nodo_supervision")
        self._condiciones = Condiciones()
        self._cmd_stop = False
        self._error = False

        self.create_subscription(EstadoTijera, "/lift/estado", self._al_recibir_tijera, 10)
        self.create_subscription(Bool, "/sistema/parada_manual", self._al_recibir_stop, 10)
        self.create_subscription(Bool, "/sistema/error", self._al_recibir_error, 10)

        self._pub_verdicto = self.create_publisher(String, "/supervision/verdicto", 10)
        self._pub_parada = self.create_publisher(Bool, "/supervision/parada_segura", 10)
        self.create_timer(0.1, self._ciclo)

    def _al_recibir_tijera(self, mensaje: EstadoTijera) -> None:
        # El homing se considera disponible si algún fin de carrera responde.
        self._condiciones = Condiciones(
            ok_init=True,
            ok_home=mensaje.fin_carrera_min,
            cmd_stop=self._cmd_stop,
            error=self._error,
        )

    def _al_recibir_stop(self, mensaje: Bool) -> None:
        self._cmd_stop = mensaje.data

    def _al_recibir_error(self, mensaje: Bool) -> None:
        self._error = mensaje.data

    def _ciclo(self) -> None:
        """Publica continuamente el veredicto de seguridad."""
        condiciones = Condiciones(
            ok_init=self._condiciones.ok_init,
            ok_home=self._condiciones.ok_home,
            cmd_stop=self._cmd_stop,
            error=self._error,
        )
        parada = hay_falla_critica(condiciones)
        veredicto = Verdicto.PARADA_SEGURA if parada else Verdicto.PERMITIR
        self._pub_verdicto.publish(String(data=veredicto.name))
        self._pub_parada.publish(Bool(data=parada))


def main(args=None) -> None:
    rclpy.init(args=args)
    nodo = NodoSupervision()
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
