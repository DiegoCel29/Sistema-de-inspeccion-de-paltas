"""Formato del tablero de visualización (puro, sin ROS)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class EstadoTablero:
    """Estado consolidado que muestra la interfaz."""
    estado_fsm: str = "INICIALIZACION"
    veredicto: str = "PERMITIR"
    altura_plataforma: float = 0.0
    arbol_actual: int = 0
    arboles_totales: int = 0
    conteo_arbol: int = 0
    conteo_total: int = 0
    ultima_alerta: str = "-"


def porcentaje_avance(arboles_inspeccionados: int, arboles_totales: int) -> float:
    """Porcentaje de árboles inspeccionados respecto al total."""
    if arboles_totales <= 0:
        return 0.0
    return 100.0 * arboles_inspeccionados / arboles_totales


def formatear_tablero(estado: EstadoTablero) -> str:
    """Genera el texto del panel de estado a partir del estado consolidado."""
    avance = porcentaje_avance(estado.arbol_actual, estado.arboles_totales)
    return "\n".join([
        "=== SISTEMA DE INSPECCIÓN DE PALTA ===",
        f"Estado: {estado.estado_fsm}    Supervisión: {estado.veredicto}",
        f"Altura plataforma: {estado.altura_plataforma:.3f} m",
        f"Árbol: {estado.arbol_actual}/{estado.arboles_totales}    Avance: {avance:.0f}%",
        f"Frutos (árbol actual): {estado.conteo_arbol}",
        f"Frutos (acumulado): {estado.conteo_total}",
        f"Última alerta: {estado.ultima_alerta}",
        "=" * 38,
    ])
