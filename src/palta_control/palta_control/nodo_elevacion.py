"""Nodo de elevación vertical: servidor de la acción Elevar."""

from __future__ import annotations

import time

import rclpy
from rclpy.action import ActionServer
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray

from palta_interfaces.action import Elevar
from palta_interfaces.msg import EstadoTijera

from .logica_elevacion import calcular_comando_pwm, elevacion_completa


class NodoElevacion(Node):
    """Eleva la plataforma a una altura de referencia con control P + sincronía."""

    def __init__(self):
        super().__init__("nodo_elevacion")
        self.declare_parameter("ganancia_kp", 4000.0)
        self.declare_parameter("ganancia_ksync", 500.0)
        self.declare_parameter("pwm_maximo", 255.0)
        self.declare_parameter("tolerancia", 0.005)        # eps_h [m]
        self.declare_parameter("tiempo_maximo", 60.0)
        self.declare_parameter("frecuencia_hz", 20.0)

        self._estado_tijera = EstadoTijera()
        self.create_subscription(EstadoTijera, "/lift/estado", self._al_recibir_estado, 10)
        self._pub_pwm = self.create_publisher(Float64MultiArray, "/lift/cmd_pwm", 10)
        self._servidor = ActionServer(self, Elevar, "elevar", self._ejecutar)

    def _al_recibir_estado(self, mensaje: EstadoTijera) -> None:
        self._estado_tijera = mensaje

    def _publicar_pwm(self, pwm_1: float, pwm_2: float) -> None:
        self._pub_pwm.publish(Float64MultiArray(data=[pwm_1, pwm_2]))

    def _ejecutar(self, handle):
        """Lazo de control hasta alcanzar la referencia o agotar el tiempo."""
        referencia = handle.request.altura_referencia
        tolerancia = self.get_parameter("tolerancia").value
        periodo = 1.0 / self.get_parameter("frecuencia_hz").value
        instante_limite = time.time() + self.get_parameter("tiempo_maximo").value

        while rclpy.ok() and time.time() < instante_limite:
            estado = self._estado_tijera
            if elevacion_completa(referencia, estado.altura, tolerancia):
                self._publicar_pwm(0.0, 0.0)
                handle.succeed()
                return Elevar.Result(alcanzado=True, altura_final=estado.altura)

            pwm_1, pwm_2 = calcular_comando_pwm(
                referencia, estado.altura_actuador_1, estado.altura_actuador_2,
                self.get_parameter("ganancia_kp").value,
                self.get_parameter("ganancia_ksync").value,
                self.get_parameter("pwm_maximo").value)
            self._publicar_pwm(pwm_1, pwm_2)
            handle.publish_feedback(Elevar.Feedback(altura_actual=estado.altura))
            time.sleep(periodo)

        # Tiempo agotado: detener y reportar fracaso.
        self._publicar_pwm(0.0, 0.0)
        handle.abort()
        return Elevar.Result(alcanzado=False, altura_final=self._estado_tijera.altura)


def main(args=None) -> None:
    rclpy.init(args=args)
    nodo = NodoElevacion()
    ejecutor = MultiThreadedExecutor()
    ejecutor.add_node(nodo)
    try:
        ejecutor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
