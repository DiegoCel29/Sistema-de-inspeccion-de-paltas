import os
from glob import glob

from setuptools import setup

NOMBRE_PAQUETE = "palta_bringup"

setup(
    name=NOMBRE_PAQUETE,
    version="0.1.0",
    packages=[],
    data_files=[
        ("share/ament_index/resource_index/packages",
         ["resource/" + NOMBRE_PAQUETE]),
        ("share/" + NOMBRE_PAQUETE, ["package.xml"]),
        (os.path.join("share", NOMBRE_PAQUETE, "launch"), glob("launch/*.py")),
        (os.path.join("share", NOMBRE_PAQUETE, "config"), glob("config/*.yaml")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="Diego",
    maintainer_email="diegoal.celis@gmail.com",
    description="Lanzamiento integrado del sistema de inspección.",
    license="MIT",
)
