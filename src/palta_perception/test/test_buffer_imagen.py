"""Tests del buffer de imagen con espera bloqueante."""

import threading
import time

import numpy as np

from palta_perception.buffer_imagen import BufferImagen


def test_devuelve_imagen_tras_actualizar():
    buffer = BufferImagen()
    imagen = np.ones((4, 4, 3), dtype=np.uint8)
    buffer.actualizar(imagen)
    assert buffer.hay_imagen()
    assert np.array_equal(buffer.esperar(tiempo_maximo=0.1), imagen)


def test_espera_vence_si_no_hay_imagen():
    buffer = BufferImagen()
    assert buffer.esperar(tiempo_maximo=0.05) is None


def test_espera_bloquea_hasta_que_llega_imagen():
    buffer = BufferImagen()
    imagen = np.full((2, 2, 3), 7, dtype=np.uint8)

    def publicar_luego():
        time.sleep(0.1)
        buffer.actualizar(imagen)

    threading.Thread(target=publicar_luego).start()
    resultado = buffer.esperar(tiempo_maximo=2.0)   # debe desbloquearse al publicar
    assert np.array_equal(resultado, imagen)


def test_reiniciar_vuelve_a_esperar():
    buffer = BufferImagen()
    buffer.actualizar(np.zeros((2, 2, 3), dtype=np.uint8))
    buffer.reiniciar()
    assert not buffer.hay_imagen()
    assert buffer.esperar(tiempo_maximo=0.05) is None
