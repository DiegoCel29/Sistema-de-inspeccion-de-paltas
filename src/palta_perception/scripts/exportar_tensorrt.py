"""Exporta pesos YOLOv8 a un motor TensorRT (.engine) para el Jetson Orin Nano.

Uso:
    python exportar_tensorrt.py --pesos pesos/palta_yolov8m.pt
"""

from __future__ import annotations

import argparse


def exportar(ruta_pesos: str, media_precision: bool = True,
             tamano_imagen: int = 640, dispositivo: str = "0") -> str:
    """Genera el motor TensorRT y devuelve su ruta."""
    from ultralytics import YOLO

    modelo = YOLO(ruta_pesos)
    return modelo.export(format="engine", half=media_precision,
                         imgsz=tamano_imagen, device=dispositivo)


if __name__ == "__main__":
    analizador = argparse.ArgumentParser(description="Exportación a TensorRT")
    analizador.add_argument("--pesos", required=True, help="ruta a los pesos .pt")
    analizador.add_argument("--fp32", action="store_true", help="usar precisión completa")
    args = analizador.parse_args()
    ruta = exportar(args.pesos, media_precision=not args.fp32)
    print("Motor TensorRT:", ruta)
