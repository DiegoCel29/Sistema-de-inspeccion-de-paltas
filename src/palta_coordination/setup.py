from setuptools import find_packages, setup

NOMBRE_PAQUETE = "palta_coordination"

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
    description="Supervisión, FSM general y planificador de misión.",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "nodo_supervision = palta_coordination.nodo_supervision:main",
            "nodo_mision = palta_coordination.nodo_mision:main",
            "nodo_demo = palta_coordination.nodo_demo:main",
        ],
    },
)
