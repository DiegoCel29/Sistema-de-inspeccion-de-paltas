# Sistema de inspección y conteo de frutos en palto — Control y procesamiento

Workspace de ROS 2 con el subsistema de control, percepción y planificación de un sistema
mecatrónico autónomo para la inspección y el conteo de frutos en plantaciones de palto, junto
con su validación digital en CoppeliaSim. Desarrollado como parte del Trabajo de Fin de Carrera
(PUCP, Ingeniería Mecatrónica).

## Arquitectura

El código está organizado en paquetes con dependencias que apuntan únicamente hacia abajo. La
lógica de control no depende del simulador: un único paquete adaptador (`coppeliasim_bridge`)
traduce las interfaces de ROS 2 a la Remote API de CoppeliaSim, de modo que puede reemplazarse
por los controladores del hardware real sin modificar el resto.

| Paquete | Contenido |
|---|---|
| `palta_core` | Geometría y cinemática directa del manipulador (producto de exponenciales). |
| `palta_perception` | Detección con YOLOv8, mapa de ocupación (OctoMap) y nube de puntos. |
| `palta_planning` | Planificador RRT\* de ascenso y verificación de colisión. |
| `palta_control` | Acciones de elevación y posicionamiento reactivo del brazo. |
| `palta_coordination` | Supervisión, máquina de estados y planificación de la misión. |
| `palta_interfaces` | Mensajes, servicios y acciones propios. |
| `palta_bringup` | Archivos de lanzamiento y parámetros. |
| `coppeliasim_bridge` | Adaptador ROS 2 ↔ CoppeliaSim y scripts de escena. |
| `palta_ui` | Interfaz de visualización. |

## Requisitos

- Ubuntu 24.04 con ROS 2 Jazzy.
- CoppeliaSim (edición EDU).
- Python: `ultralytics`, `torch`, `numpy`, `pillow`, `coppeliasim-zmqremoteapi-client`.

## Compilación

```bash
cd ~/palta_ws
colcon build
source install/setup.bash
```

Las pruebas unitarias de la lógica pura (sin ROS ni simulador) se ejecutan con:

```bash
cd ~/palta_ws/src
export PYTHONPATH=$PWD/palta_core:$PWD/palta_perception:$PWD/palta_planning:$PWD/palta_control
python -m pytest palta_core palta_perception palta_planning palta_control -q
```

## Calibración cinemática

La cinemática se calibra a partir de la escena de CoppeliaSim. Con la escena cargada y la
simulación **detenida**:

```bash
python3 src/coppeliasim_bridge/escena/calibrar_kinematica.py
```

Esto genera `src/palta_core/palta_core/calibracion_ur5.py`. Recompilar después de calibrar.

## Ejecución

Construir la escena (brazo, cámara RGB-D y ramas como obstáculos) con CoppeliaSim abierto:

```bash
python3 src/coppeliasim_bridge/escena/construir_escena.py
```

Demostración completa (elevación → ascenso reactivo evitando obstáculos → barrido de 8 poses):

```bash
ros2 launch palta_bringup demo_completo.launch.py
```

Detector de frutos (requiere los pesos entrenados en `~/palta_ws/pesos/best.pt`):

```bash
ros2 run palta_perception nodo_detector \
  --ros-args -p ruta_pesos:=$HOME/palta_ws/pesos/best.pt -p dispositivo:=cuda
```

## Autor

Diego Alberto Celis Ccoricasa

## Licencia

MIT
