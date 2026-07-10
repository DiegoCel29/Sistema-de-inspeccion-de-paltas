"""Nodo de interfaz: consolida el estado del sistema y publica el tablero."""

from __future__ import annotations

import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool, String

from palta_interfaces.msg import DeteccionArray, EstadoTijera

from .tablero import EstadoTablero, formatear_tablero

# Comandos de alto nivel admitidos desde /interfaz/comando.
COMANDOS = ("iniciar", "pausar", "detener", "reiniciar")


class NodoInterfaz(Node):
    """Suscribe el estado del sistema, lo muestra y reenvía comandos del operador."""

    def __init__(self):
        super().__init__("nodo_interfaz")
        self.declare_parameter("arboles_totales", 4)
        self._estado = EstadoTablero(
            arboles_totales=self.get_parameter("arboles_totales").value)

        self.create_subscription(String, "/supervision/verdicto", self._al_verdicto, 10)
        self.create_subscription(Bool, "/supervision/parada_segura", self._al_parada, 10)
        self.create_subscription(EstadoTijera, "/lift/estado", self._al_estado_tijera, 10)
        self.create_subscription(DeteccionArray, "/percepcion/detecciones",
                                 self._al_detecciones, 10)
        self.create_subscription(String, "/interfaz/comando", self._al_comando, 10)

        self._pub_tablero = self.create_publisher(String, "/interfaz/tablero", 10)
        self._pub_parada_manual = self.create_publisher(Bool, "/sistema/parada_manual", 10)
        self.create_timer(0.5, self._publicar_tablero)

    def _al_verdicto(self, mensaje: String) -> None:
        self._estado.veredicto = mensaje.data

    def _al_parada(self, mensaje: Bool) -> None:
        if mensaje.data:
            self._estado.ultima_alerta = "PARADA SEGURA activada"

    def _al_estado_tijera(self, mensaje: EstadoTijera) -> None:
        self._estado.altura_plataforma = mensaje.altura

    def _al_detecciones(self, mensaje: DeteccionArray) -> None:
        self._estado.conteo_arbol = len(mensaje.detecciones)

    def _al_comando(self, mensaje: String) -> None:
        """Traduce un comando del operador a la acción correspondiente."""
        comando = mensaje.data.strip().lower()
        if comando == "detener":
            self._pub_parada_manual.publish(Bool(data=True))
            self._estado.ultima_alerta = "Parada manual solicitada"
        elif comando == "reiniciar":
            self._pub_parada_manual.publish(Bool(data=False))
            self._estado.ultima_alerta = "-"

    def _publicar_tablero(self) -> None:
        texto = formatear_tablero(self._estado)
        self._pub_tablero.publish(String(data=texto))
        self.get_logger().info("\n" + texto)


def main(args=None) -> None:
    rclpy.init(args=args)
    nodo = NodoInterfaz()
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
