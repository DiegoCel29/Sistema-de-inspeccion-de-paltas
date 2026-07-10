"""Compara la FK analitica (altura_efector) con la altura real en CoppeliaSim.

Con CoppeliaSim abierto, la escena cargada y el brazo en alguna pose:
    source ~/palta_ws/install/setup.bash
    python3 verificar_fk.py
"""

from __future__ import annotations

import numpy as np
from coppeliasim_zmqremoteapi_client import RemoteAPIClient

from palta_core.geometria import altura_efector

# La POE calibrada modela la CAMARA directamente (M_HOME = pose de la camara).


def main():
    sim = RemoteAPIClient().require("sim")
    handles = [sim.getObject(f"/brazo/joint{i}") for i in range(1, 7)]
    config = np.array([sim.getJointPosition(h) for h in handles])

    base = sim.getObject("/brazo")
    camara = sim.getObject("/brazo/camara_rgbd")
    z_base = sim.getObjectPosition(base, -1)[2]
    z_camara = sim.getObjectPosition(camara, -1)[2]

    altura_real = z_camara - z_base   # altura de la camara sobre la base
    altura_fk = altura_efector(config)

    print("config (rad):", [round(c, 3) for c in config])
    print("config (deg):", [round(np.degrees(c), 1) for c in config])
    print(f"altura FK (modelo)   : {altura_fk:+.3f} m")
    print(f"altura REAL (sim)    : {altura_real:+.3f} m")
    print(f"diferencia           : {altura_fk - altura_real:+.3f} m")
    if abs(altura_fk - altura_real) > 0.05:
        print(">> Hay DESAJUSTE FK<->sim: la tabla DH no coincide con el UR5 de CoppeliaSim.")
    else:
        print(">> FK coincide con el simulador.")


if __name__ == "__main__":
    main()
