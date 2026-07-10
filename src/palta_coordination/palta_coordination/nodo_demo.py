"""Orquestador del demo: eleva la plataforma, posiciona el brazo y hace el barrido.

Secuencia: Elevar (tijera) -> PosicionarBrazo (ascenso reactivo) -> 8 poses de
inspeccion desde la config alcanzada.
"""

from __future__ import annotations

import time

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from sensor_msgs.msg import JointState

from palta_interfaces.action import Elevar, PosicionarBrazo

from palta_core.poses import poses_inspeccion
from palta_core.tipos import ConfiguracionArticular


class NodoDemo(Node):
    """Ejecuta el ciclo completo del sistema en la simulacion."""

    def __init__(self):
        super().__init__("nodo_demo")
        self.declare_parameter("altura_plataforma", 0.58)
        self.declare_parameter("altura_objetivo_brazo", 1.2)
        self.declare_parameter("segundos_por_pose", 2.5)

        self._config_actual = None
        self.create_subscription(JointState, "/arm/joint_states", self._al_estado, 10)
        self._pub_brazo = self.create_publisher(JointState, "/arm/joint_cmd", 10)
        self._cli_elevar = ActionClient(self, Elevar, "elevar")
        self._cli_brazo = ActionClient(self, PosicionarBrazo, "posicionar_brazo")

    def _al_estado(self, mensaje: JointState) -> None:
        if mensaje.position:
            self._config_actual = list(mensaje.position)

    def _enviar_y_esperar(self, cliente, objetivo):
        cliente.wait_for_server()
        futuro = cliente.send_goal_async(objetivo)
        rclpy.spin_until_future_complete(self, futuro)
        handle = futuro.result()
        futuro_resultado = handle.get_result_async()
        rclpy.spin_until_future_complete(self, futuro_resultado)
        return futuro_resultado.result().result

    def ejecutar(self) -> None:
        self.get_logger().info("== 1) Elevando la plataforma ==")
        resultado = self._enviar_y_esperar(
            self._cli_elevar,
            Elevar.Goal(altura_referencia=self.get_parameter("altura_plataforma").value))
        self.get_logger().info(
            f"   Elevacion: alcanzado={resultado.alcanzado}, altura={resultado.altura_final:.3f} m")

        self.get_logger().info("== 2) Posicionando el brazo (ascenso reactivo) ==")
        resultado = self._enviar_y_esperar(
            self._cli_brazo,
            PosicionarBrazo.Goal(altura_objetivo=self.get_parameter("altura_objetivo_brazo").value))
        self.get_logger().info(f"   Posicionamiento: exito={resultado.exito}")

        self.get_logger().info("== 3) Barrido de inspeccion (8 poses) ==")
        inicio = time.time()
        while self._config_actual is None and time.time() - inicio < 5.0:
            rclpy.spin_once(self, timeout_sec=0.1)
        if self._config_actual is None:
            self.get_logger().error("No llego /arm/joint_states; se omite el barrido.")
            return
        base = ConfiguracionArticular(tuple(self._config_actual))
        poses = poses_inspeccion(base=base)
        espera = self.get_parameter("segundos_por_pose").value
        for indice, pose in enumerate(poses, start=1):
            self._pub_brazo.publish(JointState(position=list(pose.articulaciones)))
            self.get_logger().info(f"   Pose {indice}/{len(poses)}")
            time.sleep(espera)
        self._pub_brazo.publish(JointState(position=list(base.articulaciones)))
        self.get_logger().info("== Demo completo ==")


def main(args=None) -> None:
    rclpy.init(args=args)
    nodo = NodoDemo()
    try:
        nodo.ejecutar()
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
