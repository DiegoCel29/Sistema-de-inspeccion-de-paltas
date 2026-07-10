from __future__ import annotations
import math
from coppeliasim_zmqremoteapi_client import RemoteAPIClient

CONFIG_INICIAL_GRADOS = (0.0, -80.0, 150.0, 20.0, 90.0, 0.0)

# Copa natural: ramas inclinadas (rotacion 3D), en cantidad moderada, alrededor
# de un corredor central libre. Formato: (x, y, z, alpha, beta, gamma) [rad].
RAMAS = [
    (0.34, 0.12, 1.00, math.radians(80), math.radians(15), math.radians(20)),
    (-0.32, 0.10, 1.14, math.radians(100), math.radians(-12), math.radians(120)),
    (0.16, 0.38, 1.08, math.radians(72), math.radians(18), math.radians(60)),
    (-0.20, -0.34, 1.24, math.radians(95), math.radians(-20), math.radians(150)),
    (0.38, -0.14, 1.30, math.radians(110), math.radians(10), math.radians(35)),
    (-0.36, -0.10, 1.20, math.radians(85), math.radians(22), math.radians(100)),
    (0.10, 0.28, 1.40, math.radians(76), math.radians(-16), math.radians(90)),
]
LARGO_RAMA = 0.6
DIAMETRO_RAMA = 0.04
RESOLUCION_CAMARA = [320, 240]      # baja resolucion = captura mas rapida
TAMANO_PLATAFORMA = [0.5, 0.5, 0.04]
POSICION_PLATAFORMA = [0.0, 0.0, 0.05]    # debajo del brazo; altura de reposo (altura=0)
POSICION_CAMARA = [0.0, 0.0, 0.05]
ORIENTACION_CAMARA = [0.0, 0.0, 0.0]


def construir(host="localhost", puerto=23000):
    sim = RemoteAPIClient(host, puerto).require("sim")

    print("[1/6] Cargando UR5 ...")
    ruta = sim.getStringParam(sim.stringparam_application_path) + "/models/robots/non-mobile/UR5.ttm"
    brazo = sim.loadModel(ruta)
    sim.setObjectAlias(brazo, "brazo")

    print("[2/6] Quitando los scripts del modelo (evita conflictos al renombrar) ...")
    try:
        for s in sim.getObjectsInTree(brazo, sim.object_script_type):
            sim.removeObjects([s])
    except Exception as e:
        print("       AVISO: no se pudieron quitar scripts automaticamente:", e)
        print("       Borralos a mano en la jerarquia (clic derecho en el Script > Remove).")

    print("[3/6] Renombrando articulaciones ...")
    arts = sim.getObjectsInTree(brazo, sim.object_joint_type)
    for i, h in enumerate(arts[:6], start=1):
        sim.setObjectAlias(h, f"joint{i}")
    brida = arts[-1]

    print("[4/6] Pose inicial del brazo ...")
    for h, g in zip(arts[:6], CONFIG_INICIAL_GRADOS):
        rad = math.radians(g)
        sim.setJointPosition(h, rad)          # pose estatica (sim detenida)
        sim.setJointTargetPosition(h, rad)    # target: mantiene la pose al dar Play

    print("[5/6] Camara RGB-D en la brida ...")
    try:
        cam = sim.createVisionSensor(0, RESOLUCION_CAMARA + [0, 0],
              [0.05, 10.0, math.radians(60.0), 0.05, 0.05, 0.05, 0.0, 0.0, 0.0, 0.0, 0.0])
        sim.setObjectParent(cam, brida, False)
        sim.setObjectPosition(cam, brida, POSICION_CAMARA)
        sim.setObjectOrientation(cam, brida, ORIENTACION_CAMARA)
        sim.setObjectAlias(cam, "camara_rgbd")
        print("       camara OK")
    except Exception as e:
        print("       AVISO camara:", e)

    print("[6/6] Ramas horizontales ...")
    for i, (x, y, z, alpha, beta, gamma) in enumerate(RAMAS):
        r = sim.createPrimitiveShape(sim.primitiveshape_cylinder,
            [DIAMETRO_RAMA, DIAMETRO_RAMA, LARGO_RAMA])
        sim.setObjectPosition(r, -1, [x, y, z])
        sim.setObjectOrientation(r, -1, [alpha, beta, gamma])   # rama inclinada (3D)
        sim.setObjectAlias(r, f"rama_{i}")
    print("[+] Plataforma de elevacion ...")
    plat = sim.createPrimitiveShape(sim.primitiveshape_cuboid, TAMANO_PLATAFORMA)
    sim.setObjectPosition(plat, -1, POSICION_PLATAFORMA)
    sim.setObjectInt32Param(plat, sim.shapeintparam_static, 1)   # estatica: el puente la mueve
    sim.setObjectAlias(plat, "plataforma")

    print("[+] Montando el brazo sobre la plataforma ...")
    altura_montaje = POSICION_PLATAFORMA[2] + TAMANO_PLATAFORMA[2] / 2.0
    sim.setObjectPosition(brazo, -1, [POSICION_PLATAFORMA[0],
                                      POSICION_PLATAFORMA[1], altura_montaje])

    print("Escena lista.")


if __name__ == "__main__":
    construir()
