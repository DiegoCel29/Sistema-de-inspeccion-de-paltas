"""Calibra la cinemática POE leyendo los ejes/puntos del UR5 desde CoppeliaSim.

IMPORTANTE: detiene la simulación para que las articulaciones queden de verdad
en 0 (con la sim en Play, setJointPosition no las mueve). Lee el eje y la posición
de cada articulación y la pose home de la cámara (en el marco de la base) y escribe
calibracion_ur5.py dentro del paquete palta_core.

Con CoppeliaSim abierto y la escena cargada:
    source ~/palta_ws/install/setup.bash
    python3 calibrar_kinematica.py
Luego: colcon build --packages-select palta_core && source install/setup.bash
"""

from __future__ import annotations

import os
import time

from coppeliasim_zmqremoteapi_client import RemoteAPIClient

DESTINO = os.path.expanduser(
    "~/palta_ws/src/palta_core/palta_core/calibracion_ur5.py")


def _columna_z(matriz):
    return [matriz[2], matriz[6], matriz[10]]


def _traslacion(matriz):
    return [matriz[3], matriz[7], matriz[11]]


def main():
    sim = RemoteAPIClient().require("sim")

    # 1) Detener la simulación para poder fijar las articulaciones a 0 de verdad.
    sim.stopSimulation()
    inicio = time.time()
    while sim.getSimulationState() != sim.simulation_stopped and time.time() - inicio < 5.0:
        time.sleep(0.05)

    base = sim.getObject("/brazo")
    articulaciones = [sim.getObject(f"/brazo/joint{i}") for i in range(1, 7)]

    # 2) Configuración home: todas las articulaciones en 0.
    for handle in articulaciones:
        sim.setJointPosition(handle, 0.0)

    posiciones = [round(sim.getJointPosition(h), 4) for h in articulaciones]
    print("Posiciones tras fijar a 0:", posiciones)
    if any(abs(p) > 1e-3 for p in posiciones):
        print(">> ADVERTENCIA: las articulaciones no quedaron en 0.")
        print(">> Asegúrate de que la simulación esté DETENIDA (boton Stop) y reintenta.")
        return

    # 3) Leer ejes y puntos (en el marco de la base) y la pose home de la cámara.
    ejes, puntos = [], []
    for handle in articulaciones:
        matriz = sim.getObjectMatrix(handle, base)
        ejes.append(_columna_z(matriz))
        puntos.append(_traslacion(matriz))

    camara = sim.getObject("/brazo/camara_rgbd")
    m = sim.getObjectMatrix(camara, base)
    M_home = [[m[0], m[1], m[2], m[3]],
              [m[4], m[5], m[6], m[7]],
              [m[8], m[9], m[10], m[11]],
              [0.0, 0.0, 0.0, 1.0]]

    with open(DESTINO, "w", encoding="utf-8") as archivo:
        archivo.write('"""Calibración POE del UR5 generada desde CoppeliaSim."""\n\n')
        archivo.write(f"EJES = {ejes}\n\n")
        archivo.write(f"PUNTOS = {puntos}\n\n")
        archivo.write(f"M_HOME = {M_home}\n")

    print("Calibración escrita en:", DESTINO)
    print("Ahora: colcon build --packages-select palta_core && source install/setup.bash")


if __name__ == "__main__":
    main()
