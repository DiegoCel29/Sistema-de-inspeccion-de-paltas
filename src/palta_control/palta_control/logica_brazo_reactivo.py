"""Lógica de decisión del posicionamiento reactivo del brazo (pura, sin ROS)."""

from __future__ import annotations

import numpy as np

from palta_planning.rrt_estrella import planificar_ascenso

from enum import Enum, auto


class Reaccion(Enum):
    """Reacciones posibles del planeamiento reactivo de poses."""
    COMPLETADO = auto()    # se alcanzó la altura objetivo
    AVANZAR = auto()       # hay ruta libre: ejecutar el siguiente desplazamiento
    RETROCEDER = auto()    # sin ruta, pero hubo avance previo: volver atrás
    INVIABLE = auto()      # sin ruta desde la primera configuración: posición inviable


def decidir_reaccion(altura_alcanzada: bool, ruta_encontrada: bool,
                     hubo_avance_previo: bool) -> Reaccion:
    """Decide la reacción según el estado del planificador y el historial."""
    if altura_alcanzada:
        return Reaccion.COMPLETADO
    if ruta_encontrada:
        return Reaccion.AVANZAR
    if hubo_avance_previo:
        return Reaccion.RETROCEDER
    return Reaccion.INVIABLE


def debe_detenerse(distancia_minima: float, umbral_seguridad: float) -> bool:
    """True si un obstáculo está más cerca que el umbral mínimo de seguridad."""
    return distancia_minima < umbral_seguridad


def ejecutar_ascenso_reactivo(config_inicial, limites, altura_objetivo,
                              escanear, es_libre, altura_de,
                              tolerancia: float = 0.10,
                              max_ciclos: int = 12,
                              max_iteraciones_rrt: int = 300,
                              semilla: int = 0,
                              indices_planeados=None,
                              epsilon_progreso: float = 0.02,
                              paciencia: int = 3,
                              penalizacion=None,
                              peso_penalizacion: float = 0.0,
                              distancia_de=None,
                              paso_libre: float = 0.5,
                              paso_cerca: float = 0.2,
                              umbral_libre: float = 0.30,
                              banda_altura: float = 0.05,
                              mover=None,
                              max_pasos_avance: int = 999):
    """Ciclo reactivo del Cap. 4: escaneo -> RRT* ascenso -> avanzar/retroceder/inviable.

    escanear(config)      actualiza el mapa de ocupacion con lo visto desde 'config'.
    es_libre(config)      valida colision del brazo contra el mapa.
    altura_de(config)     altura del efector (cinematica directa).

    Devuelve (config_final, reaccion_final, historial).
    """
    config = np.asarray(config_inicial, dtype=float)
    historial = [config.copy()]
    hubo_avance = False
    mejor_altura = altura_de(config)
    sin_mejora = 0

    for _ in range(max_ciclos):
        escanear(config)                       # actualiza el OctoMap
        if altura_de(config) >= altura_objetivo - tolerancia:
            return config, Reaccion.COMPLETADO, historial

        # Adaptativo: si el entorno está despejado -> paso grande y pocas iteraciones
        # (sube directo); si hay ramas cerca -> paso pequeño y exploración completa.
        # Paso adaptativo (grande si despejado), pero SIEMPRE iteraciones completas
        # para que el RRT* encuentre el camino largo hacia arriba (llegar al maximo).
        despejado = distancia_de is not None and distancia_de(config) > umbral_libre
        paso = paso_libre if despejado else paso_cerca

        ruta, _ = planificar_ascenso(config, limites, es_libre, altura_de,
                                     altura_objetivo, tolerancia, paso=paso,
                                     max_iteraciones=max_iteraciones_rrt,
                                     semilla=semilla, indices=indices_planeados,
                                     penalizacion=penalizacion,
                                     peso_penalizacion=peso_penalizacion,
                                     banda_altura=banda_altura)
        reaccion = decidir_reaccion(False, len(ruta) > 1, hubo_avance)

        if reaccion is Reaccion.AVANZAR:
            # Ejecuta el tramo completo (a pasos visibles); re-escanea al terminar.
            if mover is not None:
                tramo = ruta[1:1 + max_pasos_avance]     # avanza pocos pasos y re-escanea
                for paso_config in tramo:
                    mover(np.asarray(paso_config, dtype=float))
                config = np.asarray(tramo[-1], dtype=float)
            else:
                config = np.asarray(ruta[1], dtype=float)
            historial.append(config.copy())
            hubo_avance = True
            altura = altura_de(config)
            if altura - mejor_altura > epsilon_progreso:
                mejor_altura = altura
                sin_mejora = 0
            else:
                sin_mejora += 1
                if sin_mejora >= paciencia:       # ya no sube más: extensión máxima
                    return config, Reaccion.COMPLETADO, historial
        elif reaccion is Reaccion.RETROCEDER:
            if len(historial) > 1:
                historial.pop()
            config = historial[-1].copy()
        else:   # INVIABLE
            return config, Reaccion.INVIABLE, historial

    return config, Reaccion.COMPLETADO, historial


def ascenso_vertical_guiado(config_inicial, indices, limites, posicion_de, es_libre,
                            altura_objetivo, tolerancia: float = 0.05,
                            dz: float = 0.03, muestras: int = 40, paso: float = 0.15,
                            max_ciclos: int = 80, mover=None, escanear=None,
                            planificar_fallback=None, semilla: int = 0):
    """Ascenso vertical guiado: el efector sube en linea recta (x-y inicial fijo).

    En cada ciclo busca localmente el pequeno cambio articular que acerca el
    efector a un objetivo justo ARRIBA (misma x-y, z + dz), libre de colision.
    Si el frente esta bloqueado y hay planificar_fallback, da un paso de RRT*
    para rodear; luego retoma el ascenso vertical.

    Devuelve (config_final, Reaccion).
    """
    generador = np.random.default_rng(semilla)
    config = np.asarray(config_inicial, dtype=float)
    limites = np.asarray(limites, dtype=float)
    indices = list(indices)
    xy_objetivo = np.asarray(posicion_de(config), dtype=float)[:2]

    for _ in range(max_ciclos):
        if escanear is not None:
            escanear(config)
        z_actual = float(posicion_de(config)[2])
        if z_actual >= altura_objetivo - tolerancia:
            return config, Reaccion.COMPLETADO

        objetivo = np.array([xy_objetivo[0], xy_objetivo[1], z_actual + dz])
        distancia_actual = float(np.linalg.norm(np.asarray(posicion_de(config)) - objetivo))

        # Busqueda local: acercar el efector al objetivo vertical, sin colision.
        mejor = None
        mejor_distancia = distancia_actual
        for _ in range(muestras):
            candidata = config.copy()
            candidata[indices] += generador.uniform(-paso, paso, len(indices))
            candidata = np.clip(candidata, limites[:, 0], limites[:, 1])
            if not es_libre(candidata):
                continue
            distancia = float(np.linalg.norm(np.asarray(posicion_de(candidata)) - objetivo))
            if distancia < mejor_distancia:
                mejor_distancia, mejor = distancia, candidata

        if mejor is not None and mejor_distancia < distancia_actual - 1e-4:
            config = mejor
            if mover is not None:
                mover(config)
        elif planificar_fallback is not None:
            # Frente bloqueado -> un paso de RRT* para rodear la rama.
            ruta = planificar_fallback(config)
            if len(ruta) > 1:
                config = np.asarray(ruta[1], dtype=float)
                if mover is not None:
                    mover(config)
            else:
                return config, Reaccion.COMPLETADO
        else:
            return config, Reaccion.COMPLETADO

    return config, Reaccion.COMPLETADO
