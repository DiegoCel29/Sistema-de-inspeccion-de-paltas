"""Chequeo de colisión contra el mapa de ocupación."""

from __future__ import annotations

from typing import Callable, List

import numpy as np

from palta_perception.mapa_ocupacion import MapaOcupacion


def punto_libre(punto: np.ndarray, mapa: MapaOcupacion, distancia_segura: float) -> bool:
    """True si el punto está al menos 'distancia_segura' lejos de todo obstáculo."""
    return not mapa.hay_ocupado_cerca(punto, distancia_segura)


def configuracion_libre(configuracion: np.ndarray,
                        modelo_colision: Callable[[np.ndarray], List[np.ndarray]],
                        mapa: MapaOcupacion,
                        distancia_segura: float) -> bool:
    """True si todos los puntos del modelo de colisión del brazo están libres.

    'modelo_colision' mapea una configuración articular a los puntos que ocupa
    el brazo (p. ej. los centros de sus eslabones) en el marco del mapa.
    """
    return all(punto_libre(punto, mapa, distancia_segura)
               for punto in modelo_colision(configuracion))
