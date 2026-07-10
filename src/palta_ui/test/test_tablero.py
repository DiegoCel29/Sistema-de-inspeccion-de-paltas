"""Tests del formato del tablero."""

from palta_ui.tablero import EstadoTablero, formatear_tablero, porcentaje_avance


def test_porcentaje_avance():
    assert porcentaje_avance(2, 4) == 50.0
    assert porcentaje_avance(0, 0) == 0.0


def test_formatear_incluye_campos():
    estado = EstadoTablero(estado_fsm="INSPECCION", conteo_total=12,
                           arbol_actual=1, arboles_totales=4)
    texto = formatear_tablero(estado)
    assert "INSPECCION" in texto
    assert "Frutos (acumulado): 12" in texto
    assert "25%" in texto   # 1 de 4
