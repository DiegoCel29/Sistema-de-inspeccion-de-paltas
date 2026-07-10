"""Nodo de posicionamiento inicial: lleva el brazo a q0 y la plataforma al mínimo."""

from __future__ import annotations

import time

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Bool, Float64MultiArray

from palta_interfaces.msg import EstadoTijera

from palta_core.poses import configuracion_inicial
from .logica_inspeccion import logica_homing_completa


class NodoPosicionamientoInicial(Node):
    """Coloca el sistema en la configuración segura de traslado."""

    def __init__(self):
        super().__init__("nodo_posicionamiento_inicial")
        self.declare_parameter("pwm_descenso", -120.0)
        self.declare_parameter("frecuencia_hz", 20.0)

        self._estado_tijera = EstadoTijera()
        self.create_subscription(EstadoTijera, "/lift/estado", self._al_recibir_estado, 10)
        self._pub_brazo = self.create_publisher(JointState, "/arm/joint_cmd", 10)
        self._pub_pwm = self.create_publisher(Float64MultiArray, "/lift/cmd_pwm", 10)
        self._pub_listo = self.create_publisher(Bool, "/sistema/posicion_inicial_lista", 10)

        periodo = 1.0 / self.get_parameter("frecuencia_hz").value
        self._lectura_estable = False
        self.create_timer(periodo, self._ciclo)
        self._enviar_brazo_a_inicial()

    def _al_recibir_estado(self, mensaje: EstadoTijera) -> None:
        # La lectura se considera estable si el fin de carrera persiste entre ciclos.
        self._lectura_estable = self._estado_tijera.fin_carrera_min and mensaje.fin_carrera_min
        self._estado_tijera = mensaje

    def _enviar_brazo_a_inicial(self) -> None:
        mensaje = JointState()
        mensaje.position = list(configuracion_inicial().articulaciones)
        self._pub_brazo.publish(mensaje)

    def _ciclo(self) -> None:
        """Desciende la plataforma hasta activar el fin de carrera inferior estable."""
        if logica_homing_completa(self._estado_tijera.fin_carrera_min, self._lectura_estable):
            self._pub_pwm.publish(Float64MultiArray(data=[0.0, 0.0]))
            self._pub_listo.publish(Bool(data=True))
            return
        pwm = self.get_parameter("pwm_descenso").value
        self._pub_pwm.publish(Float64MultiArray(data=[pwm, pwm]))


def main(args=None) -> None:
    rclpy.init(args=args)
    nodo = NodoPosicionamientoInicial()
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
