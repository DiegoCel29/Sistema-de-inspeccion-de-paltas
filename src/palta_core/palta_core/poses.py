"""Generación de poses de inspección, paradas por árbol y configuración inicial."""

from __future__ import annotations

from typing import List, Optional

from .tipos import ConfiguracionArticular

# Articulaciones de la pose inicial segura para traslado (grados).
_CONFIG_INICIAL_GRADOS = (0.0, -80.0, 150.0, 20.0, 90.0, 0.0)

# Offset de la muñeca (joint5) para cada nivel de inspección (grados).
_OFFSET_PITCH_POR_NIVEL_GRADOS = (0.0, -25.0)


def configuracion_inicial() -> ConfiguracionArticular:
    """Pose inicial del brazo: q0 = (0, -80, 150, 20, 90, 0) grados."""
    return ConfiguracionArticular.desde_grados(*_CONFIG_INICIAL_GRADOS)


def paradas_arbol(numero: int = 3, paso_grados: float = 120.0) -> List[float]:
    """Ángulos (grados) de las paradas equidistantes alrededor de un árbol."""
    return [(indice * paso_grados) % 360.0 for indice in range(numero)]


def poses_inspeccion(base: Optional[ConfiguracionArticular] = None,
                     niveles: int = 2, por_nivel: int = 4) -> List[ConfiguracionArticular]:
    """Genera el barrido de inspección a partir de la configuración alcanzada.

    'base' es la configuración a altura de inspección (la que alcanza el
    posicionamiento reactivo). El barrido NO mueve el cuerpo del brazo (joint1
    fijo): solo reorienta la muñeca — joint6 rota (barrido azimutal de la cámara)
    y joint5 da 'niveles' inclinaciones. Total = niveles * por_nivel poses.
    """
    if base is None:
        base = configuracion_inicial()
    base_grados = list(base.a_grados())
    poses: List[ConfiguracionArticular] = []
    paso_barrido = 360.0 / por_nivel
    for nivel in range(niveles):
        offset_pitch = _OFFSET_PITCH_POR_NIVEL_GRADOS[nivel % len(_OFFSET_PITCH_POR_NIVEL_GRADOS)]
        for indice in range(por_nivel):
            grados = list(base_grados)
            grados[4] = base_grados[4] + offset_pitch        # joint5: nivel (offset)
            grados[5] = base_grados[5] + indice * paso_barrido  # joint6: barrido
            poses.append(ConfiguracionArticular.desde_grados(*grados))
    return poses
