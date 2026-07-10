#!/usr/bin/env bash
# ============================================================================
# instalar_ros2_palta.sh
# Instala CUDA toolkit + ROS 2 Jazzy + dependencias del proyecto en
# Ubuntu 24.04 dentro de WSL2.
#
# IMPORTANTE: el driver NVIDIA va SOLO en Windows. Aquí NO se instala el driver
# de Linux (rompería el passthrough /dev/dxg). Solo se instala el CUDA toolkit.
#
# Uso:   bash instalar_ros2_palta.sh
# ============================================================================
set -e

CUDA_VERSION_APT="12-6"          # meta-paquete cuda-toolkit-12-6 (sin driver)
CUDA_DIR="/usr/local/cuda-12.6"

echo "==> 0. Comprobaciones iniciales"
. /etc/os-release
echo "    Ubuntu detectado: ${VERSION_ID} (${VERSION_CODENAME})"
if [ "${VERSION_CODENAME}" != "noble" ]; then
  echo "    AVISO: este script asume Ubuntu 24.04 (noble) + ROS 2 Jazzy."
fi

echo "==> 1. Paquetes base"
sudo apt-get update && sudo apt-get upgrade -y
sudo apt-get install -y build-essential git curl wget gnupg2 lsb-release \
     python3-pip python3-venv locales software-properties-common

echo "==> 2. Locale UTF-8 (requerido por ROS 2)"
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8

echo "==> 3. CUDA toolkit (repositorio wsl-ubuntu, SIN driver)"
wget -qO /tmp/cuda-keyring.deb \
  https://developer.download.nvidia.com/compute/cuda/repos/wsl-ubuntu/x86_64/cuda-keyring_1.1-1_all.deb
sudo dpkg -i /tmp/cuda-keyring.deb
sudo apt-get update
sudo apt-get install -y "cuda-toolkit-${CUDA_VERSION_APT}"
grep -q "${CUDA_DIR}/bin" ~/.bashrc || \
  echo "export PATH=${CUDA_DIR}/bin:\$PATH" >> ~/.bashrc
grep -q "${CUDA_DIR}/lib64" ~/.bashrc || \
  echo "export LD_LIBRARY_PATH=${CUDA_DIR}/lib64:\$LD_LIBRARY_PATH" >> ~/.bashrc

echo "==> Verificando acceso a la GPU (nvidia-smi)"
nvidia-smi || echo "    AVISO: nvidia-smi no responde. Revisa el driver NVIDIA en WINDOWS."

echo "==> 4. ROS 2 Jazzy (método oficial ros2-apt-source)"
sudo add-apt-repository -y universe
ROS_APT_SOURCE_VERSION=$(curl -s https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest \
  | grep -F '"tag_name"' | awk -F'"' '{print $4}')
curl -L -o /tmp/ros2-apt-source.deb \
  "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.${VERSION_CODENAME}_all.deb"
sudo dpkg -i /tmp/ros2-apt-source.deb
sudo apt-get update
sudo apt-get install -y ros-jazzy-desktop ros-dev-tools python3-colcon-common-extensions
grep -q 'source /opt/ros/jazzy/setup.bash' ~/.bashrc || \
  echo 'source /opt/ros/jazzy/setup.bash' >> ~/.bashrc

echo "==> 5. Dependencias Python del proyecto"
pip install --break-system-packages numpy pillow ultralytics coppeliasim-zmqremoteapi-client
# PyTorch con CUDA (rueda cu124; torch trae su propio runtime CUDA)
pip install --break-system-packages torch torchvision \
  --index-url https://download.pytorch.org/whl/cu124

echo "==> Verificando PyTorch + CUDA"
python3 -c "import torch; print('torch', torch.__version__, '| CUDA disponible:', torch.cuda.is_available())"

echo "==> 6. Compilar el workspace (si está en ~/palta_ws)"
if [ -d "${HOME}/palta_ws/src" ]; then
  source /opt/ros/jazzy/setup.bash
  cd "${HOME}/palta_ws" && colcon build
  grep -q 'source ~/palta_ws/install/setup.bash' ~/.bashrc || \
    echo 'source ~/palta_ws/install/setup.bash' >> ~/.bashrc
  echo "    Workspace compilado."
else
  echo "    Copia el proyecto a ~/palta_ws y luego: cd ~/palta_ws && colcon build"
fi

echo ""
echo "============================================================"
echo " LISTO. Abre una terminal NUEVA para cargar el entorno."
echo " Prueba:  ros2 --help   y   python3 -c 'import torch;print(torch.cuda.is_available())'"
echo "============================================================"
