"""Lanzable de la simulacion: puente CoppeliaSim + servidores de accion.

Arranca el puente (camara bajo demanda), la elevacion y el posicionamiento
reactivo (exploracion real). El usuario envia las metas y corre el barrido.

Requiere CoppeliaSim abierto con la escena cargada.
    ros2 launch palta_bringup simulacion.launch.py
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    usar_mapa_real = LaunchConfiguration("usar_mapa_real")
    velocidad = LaunchConfiguration("velocidad_maxima")

    return LaunchDescription([
        DeclareLaunchArgument("usar_mapa_real", default_value="false",
                              description="false = exploracion real (camara); true = ground-truth"),
        DeclareLaunchArgument("velocidad_maxima", default_value="0.1",
                              description="velocidad del actuador de la tijera [m/s]"),

        Node(package="coppeliasim_bridge", executable="sim_bridge",
             name="puente_coppelia", output="screen",
             parameters=[{"frecuencia_camara_hz": 0.0,
                          "velocidad_maxima": velocidad}]),

        Node(package="palta_control", executable="nodo_elevacion",
             name="nodo_elevacion", output="screen"),

        Node(package="palta_control", executable="nodo_posicionamiento_brazo",
             name="nodo_posicionamiento_brazo", output="screen",
             parameters=[{"usar_mapa_real": usar_mapa_real}]),
    ])
