"""Cliente de la ZMQ Remote API de CoppeliaSim (envoltorio delgado)."""

from __future__ import annotations

from typing import List, Tuple


class ClienteCoppelia:
    """Acceso a la escena: handles, articulaciones, sensores y paso de simulación."""

    def __init__(self, host: str = "localhost", puerto: int = 23000):
        # Import diferido: solo se requiere al conectar con el simulador real.
        from coppeliasim_zmqremoteapi_client import RemoteAPIClient
        self._cliente = RemoteAPIClient(host, puerto)
        self.sim = self._cliente.require("sim")

    # --- ciclo de simulación ---
    def habilitar_modo_sincrono(self, habilitado: bool = True) -> None:
        """Activa el modo sincrónico (la simulación avanza por pasos explícitos)."""
        self.sim.setStepping(habilitado)

    def iniciar(self) -> None:
        self.sim.startSimulation()

    def detener(self) -> None:
        self.sim.stopSimulation()

    def paso(self) -> None:
        """Avanza un paso de simulación."""
        self.sim.step()

    # --- objetos y articulaciones ---
    def obtener_handle(self, ruta: str) -> int:
        """Handle de un objeto a partir de su alias/ruta en la escena."""
        return self.sim.getObject(ruta)

    def leer_posicion_articulacion(self, handle: int) -> float:
        return self.sim.getJointPosition(handle)

    def fijar_objetivo_posicion(self, handle: int, valor: float) -> None:
        self.sim.setJointTargetPosition(handle, valor)

    def fijar_objetivo_velocidad(self, handle: int, valor: float) -> None:
        self.sim.setJointTargetVelocity(handle, valor)

    def leer_senal_entera(self, nombre: str) -> int:
        """Lee una señal entera de la escena (p. ej. un fin de carrera)."""
        valor = self.sim.getInt32Signal(nombre)
        return int(valor) if valor is not None else 0

    # --- posicion de objetos (para la plataforma de elevacion) ---
    def leer_posicion_objeto(self, handle: int):
        """Posicion [x, y, z] del objeto respecto al mundo."""
        return self.sim.getObjectPosition(handle, -1)

    def fijar_posicion_objeto(self, handle: int, posicion) -> None:
        """Fija la posicion [x, y, z] del objeto respecto al mundo."""
        self.sim.setObjectPosition(handle, -1, list(posicion))

    # --- sensores de visión ---
    def leer_rgb(self, handle: int) -> Tuple[bytes, List[int]]:
        return self.sim.getVisionSensorImg(handle)

    def leer_profundidad(self, handle: int) -> Tuple[List[float], List[int]]:
        return self.sim.getVisionSensorDepth(handle, 0)

    def angulo_perspectiva(self, handle: int) -> float:
        """Ángulo de perspectiva del sensor (parámetro 1004)."""
        return self.sim.getObjectFloatParam(handle, self.sim.visionfloatparam_perspective_angle)
