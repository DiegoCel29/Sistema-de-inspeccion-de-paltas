"""Detector de frutos: preprocesamiento, interfaz y modelo YOLO (ultralytics)."""

from __future__ import annotations

from dataclasses import replace
from typing import List, Optional, Protocol, Sequence

import numpy as np

from palta_core.tipos import Deteccion

# Clase unificada de salida para "palta" (fusiona Apto / No_Apto en una sola).
CLASE_PALTA = 0


def preprocesar(imagen_rgb: np.ndarray, tamano=(640, 640)) -> np.ndarray:
    """Redimensiona (vecino más cercano) y normaliza la imagen a [0, 1]."""
    alto_obj, ancho_obj = tamano
    alto, ancho = imagen_rgb.shape[:2]
    indices_filas = np.linspace(0, alto - 1, alto_obj).astype(int)
    indices_columnas = np.linspace(0, ancho - 1, ancho_obj).astype(int)
    redimensionada = imagen_rgb[np.ix_(indices_filas, indices_columnas)]
    return redimensionada.astype(np.float32) / 255.0


def convertir_resultados_yolo(resultados) -> List[Deteccion]:
    """Traduce la salida de ultralytics a una lista de objetos Deteccion (puro)."""
    detecciones: List[Deteccion] = []
    if not len(resultados):
        return detecciones
    for caja in resultados[0].boxes:
        x1, y1, x2, y2 = (float(valor) for valor in caja.xyxy[0].tolist())
        detecciones.append(Deteccion(
            centro_x=(x1 + x2) / 2.0,
            centro_y=(y1 + y2) / 2.0,
            ancho=x2 - x1,
            alto=y2 - y1,
            clase=int(caja.cls[0]),
            confianza=float(caja.conf[0]),
        ))
    return detecciones


def unificar_clase(detecciones: List[Deteccion], clase: int) -> List[Deteccion]:
    """Reasigna todas las detecciones a una misma clase (p. ej. fusionar en 'palta')."""
    return [replace(deteccion, clase=clase) for deteccion in detecciones]


class DetectorFrutos(Protocol):
    """Interfaz del detector. Permite intercambiar el modelo real por un stub."""

    def detectar(self, imagen_rgb: np.ndarray) -> List[Deteccion]:
        ...


class DetectorStub:
    """Detector de prueba: devuelve detecciones predefinidas (para sim y tests)."""

    def __init__(self, detecciones: List[Deteccion]):
        self._detecciones = detecciones

    def detectar(self, imagen_rgb: np.ndarray) -> List[Deteccion]:
        """Ignora la imagen y devuelve las detecciones cargadas."""
        return list(self._detecciones)


class DetectorYolo:
    """Detector basado en YOLOv8 (ultralytics) con pesos entrenados.

    Por defecto detecta TODAS las clases del modelo y, si 'clase_unificada' no es
    None, las reporta como una sola clase (útil para contar 'palta' sin distinguir
    Apto / No_Apto). En el Jetson conviene dispositivo='cuda' y pesos TensorRT.
    """

    def __init__(self,
                 ruta_pesos: str,
                 umbral_confianza: float = 0.25,
                 dispositivo: Optional[str] = None,
                 clases: Optional[Sequence[int]] = None,
                 clase_unificada: Optional[int] = CLASE_PALTA,
                 tamano_inferencia: int = 640,
                 modelo=None):
        """clases: clases a detectar (None = todas).
        clase_unificada: si no es None, todas las detecciones se reportan con esa clase.
        modelo: inyección de un modelo ya cargado (para pruebas).
        """
        self._umbral_confianza = umbral_confianza
        self._dispositivo = dispositivo
        self._clases = list(clases) if clases is not None else None
        self._clase_unificada = clase_unificada
        self._tamano_inferencia = tamano_inferencia
        if modelo is not None:
            self._modelo = modelo
        else:
            from ultralytics import YOLO
            self._modelo = YOLO(ruta_pesos)

    def detectar(self, imagen_rgb: np.ndarray) -> List[Deteccion]:
        """Ejecuta la inferencia y devuelve las detecciones (clases unificadas si aplica)."""
        resultados = self._modelo.predict(
            imagen_rgb,
            conf=self._umbral_confianza,
            classes=self._clases,
            imgsz=self._tamano_inferencia,
            device=self._dispositivo,
            verbose=False,
        )
        detecciones = convertir_resultados_yolo(resultados)
        if self._clase_unificada is not None:
            detecciones = unificar_clase(detecciones, self._clase_unificada)
        return detecciones

    def exportar_tensorrt(self, media_precision: bool = True) -> str:
        """Exporta los pesos a un motor TensorRT (.engine) para el Jetson."""
        return self._modelo.export(format="engine", half=media_precision,
                                   imgsz=self._tamano_inferencia,
                                   device=self._dispositivo)
