"""Barrido de inspección: recorre las 8 poses desde la configuración ALCANZADA.

Tras el posicionamiento reactivo (el brazo ya en la copa), este script lee la
config actual del brazo y genera las poses de inspección sobre esa base
(joint1 fijo; barrido con la muñeca joint5/joint6, 2 niveles x 4 orientaciones).

Con el puente corriendo y el brazo ya posicionado:
    source ~/palta_ws/install/setup.bash
    python3 barrido_inspeccion.py
"""

from __future__ import annotations

import time

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

from palta_core.poses import poses_inspeccion
from palta_core.tipos import ConfiguracionArticular


class BarridoInspeccion(Node):
    """Recorre las poses de inspección partiendo de la configuración actual del brazo."""

    def __init__(self):
        super().__init__("barrido_inspeccion")
        self.declare_parameter("segundos_por_pose", 2.5)
        self._config_actual = None
        self.create_subscription(JointState, "/arm/joint_states", self._al_estado, 10)
        self._pub = self.create_publisher(JointState, "/arm/joint_cmd", 10)

    def _al_estado(self, mensaje: JointState) -> None:
        if mensaje.position:
            self._config_actual = list(mensaje.position)

    def _esperar_config(self, tiempo_maximo: float = 5.0):
        inicio = time.time()
        while self._config_actual is None and time.time() - inicio < tiempo_maximo:
            rclpy.spin_once(self, timeout_sec=0.1)
        return self._config_actual

    def barrer(self) -> None:
        base_rad = self._esperar_config()
        if base_rad is None:
            self.get_logger().error("No llegó /arm/joint_states (¿está el puente corriendo?).")
            return
        base = ConfiguracionArticular(tuple(base_rad))
        poses = poses_inspeccion(base=base)          # sobre la config ALCANZADA
        espera = self.get_parameter("segundos_por_pose").value
        self.get_logger().info(
            f"Barrido de inspección: {len(poses)} poses desde la config alcanzada.")
        for indice, pose in enumerate(poses, start=1):
            self._pub.publish(JointState(position=list(pose.articulaciones)))
            self.get_logger().info(f"Pose {indice}/{len(poses)}")
            time.sleep(espera)
        self._pub.publish(JointState(position=list(base.articulaciones)))
        self.get_logger().info("Barrido completo. Vuelta a la config de inspección.")


def main(args=None) -> None:
    rclpy.init(args=args)
    nodo = BarridoInspeccion()
    try:
        nodo.barrer()
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
