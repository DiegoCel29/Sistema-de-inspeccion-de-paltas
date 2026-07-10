"""Demo completo automatizado: puente + elevacion + posicionamiento + orquestador.

Hace todo solo: eleva -> posiciona (ascenso) -> barrido de 8 poses.
Requiere CoppeliaSim abierto con la escena cargada.
    ros2 launch palta_bringup demo_completo.launch.py
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, TimerAction
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    usar_mapa_real = LaunchConfiguration("usar_mapa_real")

    return LaunchDescription([
        DeclareLaunchArgument("usar_mapa_real", default_value="true",
                              description="true = ground-truth (confiable); false = exploracion real"),

        Node(package="coppeliasim_bridge", executable="sim_bridge",
             name="puente_coppelia", output="screen",
             parameters=[{"frecuencia_camara_hz": 0.0, "velocidad_maxima": 0.1}]),
        Node(package="palta_control", executable="nodo_elevacion",
             name="nodo_elevacion", output="screen"),
        Node(package="palta_control", executable="nodo_posicionamiento_brazo",
             name="nodo_posicionamiento_brazo", output="screen",
             parameters=[{"usar_mapa_real": usar_mapa_real}]),

        TimerAction(period=5.0, actions=[
            Node(package="palta_coordination", executable="nodo_demo",
                 name="nodo_demo", output="screen"),
        ]),
    ])
