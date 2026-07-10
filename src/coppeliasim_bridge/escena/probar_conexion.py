"""Prueba mínima de conexión con CoppeliaSim por la ZMQ Remote API.

Con CoppeliaSim ABIERTO, ejecuta:
    python3 probar_conexion.py
"""

from coppeliasim_zmqremoteapi_client import RemoteAPIClient


def main():
    cliente = RemoteAPIClient()          # localhost:23000 por defecto
    sim = cliente.require("sim")
    version = sim.getInt32Param(sim.intparam_program_version)
    print("Conexion OK con CoppeliaSim.")
    print("  Version del programa:", version)
    print("  Estado de simulacion:", sim.getSimulationState())
    print("  Objetos en la escena:", len(sim.getObjectsInTree(sim.handle_scene)))


if __name__ == "__main__":
    main()
