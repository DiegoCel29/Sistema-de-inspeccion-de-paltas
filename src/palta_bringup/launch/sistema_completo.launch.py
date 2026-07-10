"""Lanza el sistema completo: puente, control, coordinación, percepción e interfaz.

Requiere CoppeliaSim abierto con la escena cargada (ver
coppeliasim_bridge/escena/construir_escena.py).
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    parametros = os.path.join(
        get_package_share_directory("palta_bringup"), "config", "parametros.yaml")

    def nodo(paquete, ejecutable):
        return Node(package=paquete, executable=ejecutable, name=ejecutable,
                    parameters=[parametros], output="screen")

    return LaunchDescription([
        # Adaptador con CoppeliaSim.
        Node(package="coppeliasim_bridge", executable="sim_bridge",
             name="puente_coppelia", parameters=[parametros], output="screen"),
        # Control de movimiento.
        nodo("palta_control", "nodo_posicionamiento_inicial"),
        nodo("palta_control", "nodo_elevacion"),
        nodo("palta_control", "nodo_posicionamiento_brazo"),
        nodo("palta_control", "nodo_secuencia_inspeccion"),
        # Percepción (espera imágenes externas).
        nodo("palta_perception", "nodo_detector"),
        # Coordinación.
        nodo("palta_coordination", "nodo_supervision"),
        nodo("palta_coordination", "nodo_mision"),
        # Interfaz de visualización.
        nodo("palta_ui", "nodo_interfaz"),
    ])
