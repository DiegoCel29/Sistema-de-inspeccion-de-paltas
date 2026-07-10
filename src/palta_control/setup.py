from setuptools import find_packages, setup

NOMBRE_PAQUETE = "palta_control"

setup(
    name=NOMBRE_PAQUETE,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages",
         ["resource/" + NOMBRE_PAQUETE]),
        ("share/" + NOMBRE_PAQUETE, ["package.xml"]),
    ],
    install_requires=["setuptools", "numpy"],
    zip_safe=True,
    maintainer="Diego",
    maintainer_email="diegoal.celis@gmail.com",
    description="Nodos de control de movimiento del sistema de inspección.",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "nodo_elevacion = palta_control.nodo_elevacion:main",
            "nodo_posicionamiento_inicial = palta_control.nodo_posicionamiento_inicial:main",
            "nodo_posicionamiento_brazo = palta_control.nodo_posicionamiento_brazo:main",
            "nodo_secuencia_inspeccion = palta_control.nodo_secuencia_inspeccion:main",
        ],
    },
)
