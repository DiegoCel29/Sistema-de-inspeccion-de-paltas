from setuptools import find_packages, setup

NOMBRE_PAQUETE = "palta_ui"

setup(
    name=NOMBRE_PAQUETE,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages",
         ["resource/" + NOMBRE_PAQUETE]),
        ("share/" + NOMBRE_PAQUETE, ["package.xml"]),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Diego",
    maintainer_email="diegoal.celis@gmail.com",
    description="Interfaz de visualización del sistema de inspección.",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "nodo_interfaz = palta_ui.nodo_interfaz:main",
        ],
    },
)
