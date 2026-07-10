import os
from glob import glob

from setuptools import find_packages, setup

NOMBRE_PAQUETE = "coppeliasim_bridge"

setup(
    name=NOMBRE_PAQUETE,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=[
        ("share/ament_index/resource_index/packages",
         ["resource/" + NOMBRE_PAQUETE]),
        ("share/" + NOMBRE_PAQUETE, ["package.xml"]),
        (os.path.join("share", NOMBRE_PAQUETE, "config"), glob("config/*.yaml")),
        (os.path.join("share", NOMBRE_PAQUETE, "launch"), glob("launch/*.py")),
    ],
    install_requires=["setuptools", "numpy"],
    zip_safe=True,
    maintainer="Diego",
    maintainer_email="diegoal.celis@gmail.com",
    description="Adaptador entre la escena CoppeliaSim y ROS 2 (ZMQ Remote API).",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "sim_bridge = coppeliasim_bridge.sim_bridge_node:main",
        ],
    },
)
