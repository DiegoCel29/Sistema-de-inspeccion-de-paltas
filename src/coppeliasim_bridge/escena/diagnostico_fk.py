"""Vuelca los datos para depurar la cinemática POE vs el simulador.

Con CoppeliaSim abierto, escena cargada y el brazo en cualquier pose:
    source ~/palta_ws/install/setup.bash
    python3 diagnostico_fk.py
Pega TODA la salida.
"""

from __future__ import annotations

import numpy as np
from coppeliasim_zmqremoteapi_client import RemoteAPIClient

from palta_core import kinematica_poe

try:
    from palta_core.calibracion_ur5 import EJES, PUNTOS, M_HOME
    HAY_CAL = True
except Exception:
    HAY_CAL = False


def main():
    sim = RemoteAPIClient().require("sim")
    base = sim.getObject("/brazo")
    joints = [sim.getObject(f"/brazo/joint{i}") for i in range(1, 7)]
    camara = sim.getObject("/brazo/camara_rgbd")

    config = [sim.getJointPosition(h) for h in joints]
    cam_real = sim.getObjectPosition(camara, base)        # cámara en marco base

    print("=== CONFIG ===")
    print("config (rad):", [round(c, 4) for c in config])
    print("camara REAL (base):", [round(v, 4) for v in cam_real])

    print("=== EJES de las articulaciones (z en base, config actual) ===")
    for i, h in enumerate(joints, 1):
        m = sim.getObjectMatrix(h, base)
        z = [round(m[2], 4), round(m[6], 4), round(m[10], 4)]
        p = [round(m[3], 4), round(m[7], 4), round(m[11], 4)]
        print(f"  joint{i}: z={z}  pos={p}")

    if HAY_CAL:
        print("=== CALIBRACION guardada ===")
        print("EJES =", EJES)
        print("PUNTOS =", PUNTOS)
        print("M_HOME =", M_HOME)
        poe = kinematica_poe.cinematica_poe(np.array(config),
                                            np.array(EJES), np.array(PUNTOS),
                                            np.array(M_HOME))
        print("camara POE (base):", [round(v, 4) for v in poe[:3, 3]])
    else:
        print("(No hay calibracion_ur5.py todavia)")


if __name__ == "__main__":
    main()
