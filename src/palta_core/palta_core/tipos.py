"""Tipos de datos comunes del sistema de inspección (sin estado, sin ROS)."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Tuple

import numpy as np


@dataclass(frozen=True)
class Deteccion:
    """Caja delimitadora entregada por el detector. d = (x, y, w, h, c, p)."""
    centro_x: float          # centro de la caja en píxeles (eje horizontal)
    centro_y: float          # centro de la caja en píxeles (eje vertical)
    ancho: float             # ancho de la caja en píxeles
    alto: float              # alto de la caja en píxeles
    clase: int               # clase detectada (0 = palta)
    confianza: float         # probabilidad asignada por el modelo [0, 1]


@dataclass(frozen=True)
class ConfiguracionArticular:
    """Configuración de las 6 articulaciones del DOBOT Nova 5, en radianes."""
    articulaciones: Tuple[float, ...]

    @classmethod
    def desde_grados(cls, *grados: float) -> "ConfiguracionArticular":
        """Construye la configuración a partir de ángulos en grados."""
        return cls(tuple(math.radians(angulo) for angulo in grados))

    def a_grados(self) -> Tuple[float, ...]:
        """Devuelve las articulaciones en grados."""
        return tuple(math.degrees(angulo) for angulo in self.articulaciones)


@dataclass(frozen=True)
class Fruto:
    """Fruto registrado, identificado por su posición 3D en el marco del árbol."""
    posicion_ref: np.ndarray   # vector (3,) en metros


@dataclass
class RegistroFrutos:
    """Conjunto de frutos únicos detectados en un árbol (contenedor de datos)."""
    frutos: List[Fruto] = field(default_factory=list)

    @property
    def conteo(self) -> int:
        """Número de frutos únicos registrados."""
        return len(self.frutos)

    def reiniciar(self) -> None:
        """Vacía el registro (se llama al cambiar de árbol)."""
        self.frutos.clear()
