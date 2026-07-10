from setuptools import find_packages, setup

NOMBRE_PAQUETE = "palta_core"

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
    description="Subfunciones puras del sistema de inspección de palta (sin ROS).",
    license="MIT",
    tests_require=["pytest"],
)
