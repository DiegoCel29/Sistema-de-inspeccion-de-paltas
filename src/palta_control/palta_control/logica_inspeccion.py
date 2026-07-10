"""Orquestación de la secuencia de inspección (pura, con dependencias inyectadas)."""

from __future__ import annotations

from typing import Callable, List

import numpy as np

from palta_core.tipos import ConfiguracionArticular, RegistroFrutos


def ejecutar_inspeccion(poses: List[ConfiguracionArticular],
                        capturar: Callable,
                        validar: Callable,
                        transformar: Callable,
                        asociador,
                        registro: RegistroFrutos) -> int:
    """Recorre las poses, integra detecciones y devuelve el conteo final.

    capturar(pose)        -> lista de detecciones desde esa pose.
    validar(detecciones)  -> lista de detecciones válidas con posición 3D en cámara.
    transformar(pose, p_cam) -> posición 3D en el marco del árbol.
    asociador             -> AsociadorVistas (integra evitando duplicados).
    """
    for pose in poses:
        detecciones = capturar(pose)
        for valida in validar(detecciones):
            posicion_ref = transformar(pose, valida.posicion_camara)
            asociador.integrar(registro, np.asarray(posicion_ref, dtype=float))
    return registro.conteo


def logica_homing_completa(fin_carrera_min: bool, lectura_estable: bool) -> bool:
    """El homing de la plataforma termina cuando el fin de carrera está activo y estable."""
    return fin_carrera_min and lectura_estable
