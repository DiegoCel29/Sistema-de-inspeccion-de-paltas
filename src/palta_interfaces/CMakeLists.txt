cmake_minimum_required(VERSION 3.8)
project(palta_interfaces)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "msg/Deteccion.msg"
  "msg/DeteccionArray.msg"
  "msg/EstadoTijera.msg"
  "msg/ConteoFrutos.msg"
  "srv/CapturarPose.srv"
  "srv/PlanificarRuta.srv"
  "action/Elevar.action"
  "action/PosicionarBrazo.action"
  "action/EjecutarInspeccion.action"
  DEPENDENCIES std_msgs
)

ament_package()
