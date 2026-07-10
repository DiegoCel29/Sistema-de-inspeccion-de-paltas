"""Entrenamiento de YOLOv8m para la detección de palta (transfer learning).

Uso:
    python entrenar_yolo.py --datos ruta/al/data.yaml --epocas 100

El data.yaml corresponde al dataset Avocado Detection (v2) de Roboflow, exportado
en formato YOLOv8. Parte de los pesos preentrenados 'yolov8m.pt' (COCO) para
aprovechar el aprendizaje por transferencia.
"""

from __future__ import annotations

import argparse


def entrenar(ruta_datos: str,
             pesos_base: str = "yolov8m.pt",
             epocas: int = 100,
             tamano_imagen: int = 640,
             tamano_lote: int = 16,
             dispositivo: str = "0",
             nombre_experimento: str = "palta_yolov8m") -> str:
    """Entrena el detector y devuelve la ruta de los mejores pesos."""
    from ultralytics import YOLO

    modelo = YOLO(pesos_base)
    resultados = modelo.train(
        data=ruta_datos,
        epochs=epocas,
        imgsz=tamano_imagen,
        batch=tamano_lote,
        device=dispositivo,
        name=nombre_experimento,
        # Aumentos que simulan condiciones de campo (iluminación, escala, oclusión).
        hsv_v=0.4, scale=0.5, degrees=10.0, fliplr=0.5, mosaic=1.0,
    )
    # ultralytics guarda los mejores pesos en runs/detect/<nombre>/weights/best.pt
    return str(resultados.save_dir / "weights" / "best.pt")


def _leer_argumentos() -> argparse.Namespace:
    analizador = argparse.ArgumentParser(description="Entrenamiento YOLOv8m para palta")
    analizador.add_argument("--datos", required=True, help="ruta al data.yaml")
    analizador.add_argument("--pesos-base", default="yolov8m.pt")
    analizador.add_argument("--epocas", type=int, default=100)
    analizador.add_argument("--imagen", type=int, default=640)
    analizador.add_argument("--lote", type=int, default=16)
    analizador.add_argument("--dispositivo", default="0")
    return analizador.parse_args()


if __name__ == "__main__":
    args = _leer_argumentos()
    ruta_mejores = entrenar(args.datos, args.pesos_base, args.epocas,
                            args.imagen, args.lote, args.dispositivo)
    print("Mejores pesos:", ruta_mejores)
