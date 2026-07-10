"""Buffer de imagen con espera bloqueante (latch seguro entre hilos)."""

from __future__ import annotations

import threading
from typing import Optional

import numpy as np


class BufferImagen:
    """Almacena la última imagen recibida y permite esperar hasta que llegue una.

    Pensado para que el modelo de detección espere a recibir una imagen (p. ej.
    publicada manualmente desde un tópico) antes de procesar.
    """

    def __init__(self):
        self._evento = threading.Event()
        self._candado = threading.Lock()
        self._imagen: Optional[np.ndarray] = None

    def actualizar(self, imagen: np.ndarray) -> None:
        """Guarda una nueva imagen y despierta a quien esté esperando."""
        with self._candado:
            self._imagen = imagen
        self._evento.set()

    def esperar(self, tiempo_maximo: Optional[float] = None) -> Optional[np.ndarray]:
        """Bloquea hasta que haya una imagen disponible.

        Devuelve la imagen, o None si vence 'tiempo_maximo' (None = sin límite).
        """
        if not self._evento.wait(tiempo_maximo):
            return None
        with self._candado:
            return self._imagen

    def hay_imagen(self) -> bool:
        """Indica si ya se recibió al menos una imagen."""
        return self._evento.is_set()

    def reiniciar(self) -> None:
        """Olvida la imagen actual para volver a esperar una nueva."""
        self._evento.clear()
        with self._candado:
            self._imagen = None
