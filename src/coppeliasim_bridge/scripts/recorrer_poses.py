"""Recorre las 8 poses de inspeccion publicandolas en /arm/joint_cmd.

Con el puente corriendo y la escena cargada:
    source ~/palta_ws/install/setup.bash
    python3 recorrer_poses.py
"""

from __future__ import annotations

import time

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

from palta_core.poses import configuracion_inicial, poses_inspeccion


class RecorrerPoses(Node):
    """Publica secuencialmente las poses de inspeccion al brazo."""

    def __init__(self):
        super().__init__("recorrer_poses")
        self.declare_parameter("segundos_por_pose", 3.0)
        self._pub = self.create_publisher(JointState, "/arm/joint_cmd", 10)

    def _enviar(self, configuracion) -> None:
        mensaje = JointState()
        mensaje.position = list(configuracion.articulaciones)
        self._pub.publish(mensaje)

    def recorrer(self) -> None:
        espera = self.get_parameter("segundos_por_pose").value
        poses = poses_inspeccion()
        self.get_logger().info(f"Recorriendo {len(poses)} poses de inspeccion.")
        for indice, pose in enumerate(poses, start=1):
            self._enviar(pose)
            grados = [round(g, 0) for g in pose.a_grados()]
            self.get_logger().info(f"Pose {indice}/{len(poses)}: {grados}")
            time.sleep(espera)
        # Regresar a la pose inicial segura.
        self._enviar(configuracion_inicial())
        self.get_logger().info("Recorrido completo. Vuelta a la pose inicial.")


def main(args=None) -> None:
    rclpy.init(args=args)
    nodo = RecorrerPoses()
    try:
        nodo.recorrer()
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
