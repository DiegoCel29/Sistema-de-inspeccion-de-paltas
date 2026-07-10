"""Planificador RRT* en el espacio articular del brazo."""

from __future__ import annotations

from typing import Callable, List, Optional

import numpy as np


def rrt_estrella(config_inicial: np.ndarray,
                 config_objetivo: np.ndarray,
                 limites: np.ndarray,
                 es_libre: Callable[[np.ndarray], bool],
                 paso: float = 0.2,
                 radio_vecindad: float = 0.5,
                 sesgo_objetivo: float = 0.1,
                 tolerancia_objetivo: float = 0.2,
                 max_iteraciones: int = 2000,
                 semilla: int = 0) -> Optional[List[np.ndarray]]:
    """Calcula una ruta articular libre de colisión entre dos configuraciones.

    'limites' es un arreglo (n, 2) con [min, max] por articulación.
    'es_libre' valida si una configuración está libre de colisión.
    Devuelve la lista de configuraciones de la ruta o None si no se encontró.
    """
    generador = np.random.default_rng(semilla)
    inicial = np.asarray(config_inicial, dtype=float)
    objetivo = np.asarray(config_objetivo, dtype=float)
    limites = np.asarray(limites, dtype=float)

    nodos: List[np.ndarray] = [inicial]
    padres: List[int] = [-1]
    costos: List[float] = [0.0]

    def muestrear() -> np.ndarray:
        """Muestrea una configuración, con sesgo ocasional hacia el objetivo."""
        if generador.random() < sesgo_objetivo:
            return objetivo.copy()
        return generador.uniform(limites[:, 0], limites[:, 1])

    def indice_mas_cercano(configuracion: np.ndarray) -> int:
        """Índice del nodo más cercano en el árbol."""
        distancias = [np.linalg.norm(nodo - configuracion) for nodo in nodos]
        return int(np.argmin(distancias))

    def dirigir(desde: np.ndarray, hacia: np.ndarray) -> np.ndarray:
        """Avanza desde un nodo hacia un objetivo a lo sumo 'paso'."""
        vector = hacia - desde
        distancia = np.linalg.norm(vector)
        if distancia <= paso:
            return hacia.copy()
        return desde + vector / distancia * paso

    for _ in range(max_iteraciones):
        muestra = muestrear()
        indice_cercano = indice_mas_cercano(muestra)
        nuevo = dirigir(nodos[indice_cercano], muestra)
        if not es_libre(nuevo):
            continue

        vecinos = [i for i, nodo in enumerate(nodos)
                   if np.linalg.norm(nodo - nuevo) <= radio_vecindad]

        # Elegir el padre que minimiza el costo acumulado.
        mejor_padre = indice_cercano
        mejor_costo = costos[indice_cercano] + np.linalg.norm(nodos[indice_cercano] - nuevo)
        for indice in vecinos:
            costo = costos[indice] + np.linalg.norm(nodos[indice] - nuevo)
            if costo < mejor_costo:
                mejor_padre, mejor_costo = indice, costo

        nodos.append(nuevo)
        padres.append(mejor_padre)
        costos.append(mejor_costo)
        indice_nuevo = len(nodos) - 1

        # Recablear vecinos si mejora su costo a través del nuevo nodo.
        for indice in vecinos:
            costo = mejor_costo + np.linalg.norm(nuevo - nodos[indice])
            if costo < costos[indice]:
                padres[indice] = indice_nuevo
                costos[indice] = costo

        if np.linalg.norm(nuevo - objetivo) <= tolerancia_objetivo:
            return _reconstruir_ruta(nodos, padres, indice_nuevo) + [objetivo]

    return None


def _reconstruir_ruta(nodos: List[np.ndarray], padres: List[int],
                      indice_final: int) -> List[np.ndarray]:
    """Reconstruye la ruta desde la raíz hasta el nodo dado."""
    ruta: List[np.ndarray] = []
    indice = indice_final
    while indice != -1:
        ruta.append(nodos[indice])
        indice = padres[indice]
    return list(reversed(ruta))


def planificar_ascenso(config_inicial: np.ndarray,
                       limites: np.ndarray,
                       es_libre,
                       altura_de,
                       altura_objetivo: float,
                       tolerancia: float = 0.10,
                       paso: float = 0.2,
                       radio_vecindad: float = 0.5,
                       max_iteraciones: int = 1000,
                       semilla: int = 0,
                       indices=None,
                       penalizacion=None,
                       peso_penalizacion: float = 0.0,
                       banda_altura: float = 0.05):
    """RRT* que asciende: explora hacia configuraciones que elevan el efector.

    Devuelve (ruta, mejor_altura): la ruta articular desde la config inicial
    hasta la configuracion libre de colision con MAYOR altura del efector
    encontrada. Para antes si alcanza 'altura_objetivo' dentro de 'tolerancia'.

    es_libre(config) -> bool        valida colision (cuerpo del brazo vs OctoMap).
    altura_de(config) -> float      altura del efector (cinematica directa).
    """
    generador = np.random.default_rng(semilla)
    inicial = np.asarray(config_inicial, dtype=float)
    limites = np.asarray(limites, dtype=float)
    indices = list(range(len(inicial))) if indices is None else list(indices)

    def penal(config):
        return float(penalizacion(config)) if penalizacion is not None else 0.0

    nodos = [inicial]
    padres = [-1]
    costos = [0.0]
    alturas = [altura_de(inicial)]
    penalidades = [penal(inicial)]

    def dirigir(desde, hacia):
        vector = hacia - desde
        distancia = np.linalg.norm(vector)
        return hacia.copy() if distancia <= paso else desde + vector / distancia * paso

    for _ in range(max_iteraciones):
        muestra = inicial.copy()
        muestra[indices] = generador.uniform(limites[indices, 0], limites[indices, 1])
        indice_cercano = int(np.argmin([np.linalg.norm(n - muestra) for n in nodos]))
        nuevo = dirigir(nodos[indice_cercano], muestra)
        if not es_libre(nuevo):
            continue

        vecinos = [i for i, n in enumerate(nodos)
                   if np.linalg.norm(n - nuevo) <= radio_vecindad]
        mejor_padre = indice_cercano
        mejor_costo = costos[indice_cercano] + np.linalg.norm(nodos[indice_cercano] - nuevo)
        for indice in vecinos:
            costo = costos[indice] + np.linalg.norm(nodos[indice] - nuevo)
            if costo < mejor_costo:
                mejor_padre, mejor_costo = indice, costo

        nodos.append(nuevo)
        padres.append(mejor_padre)
        costos.append(mejor_costo)
        indice_nuevo = len(nodos) - 1

        for indice in vecinos:
            costo = mejor_costo + np.linalg.norm(nuevo - nodos[indice])
            if costo < costos[indice]:
                padres[indice] = indice_nuevo
                costos[indice] = costo

        alturas.append(altura_de(nuevo))
        penalidades.append(penal(nuevo))
        if max(alturas) >= altura_objetivo - tolerancia:
            break

    # Selección en dos niveles: primero mayor altura (dentro de 'banda_altura'),
    # luego menor penalización. Evita el retroceso greedy por el peso del desvío.
    altura_max = max(alturas)
    candidatos = [i for i, a in enumerate(alturas) if a >= altura_max - banda_altura]
    mejor_indice = min(candidatos, key=lambda i: penalidades[i])
    return _reconstruir_ruta(nodos, padres, mejor_indice), alturas[mejor_indice]
