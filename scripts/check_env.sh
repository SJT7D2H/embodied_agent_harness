#!/usr/bin/env bash
# Environment fingerprint for the gate files (02 §0.4, §9 exit gate).
# Prints the exact strings a reader needs to reproduce a run; never modifies anything.
# No `set -u`: the ROS 2 setup scripts reference unset variables (AMENT_TRACE_SETUP_FILES).
set -o pipefail

echo "== OS =="
grep -E '^(PRETTY_NAME|VERSION_ID)=' /etc/os-release
uname -a

echo
echo "== resources =="
nproc
free -h | head -3

echo
echo "== WSL / GPU =="
ls -d /dev/dxg >/dev/null 2>&1 && echo "/dev/dxg present" || echo "/dev/dxg MISSING"
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader 2>/dev/null \
  || echo "nvidia-smi unavailable"

echo
echo "== ROS 2 =="
if [ -f /opt/ros/jazzy/setup.bash ]; then
  # shellcheck disable=SC1091
  source /opt/ros/jazzy/setup.bash
  echo "ROS_DISTRO=${ROS_DISTRO}"
  echo "ROS_VERSION=${ROS_VERSION}"
  echo "ROS_AUTOMATIC_DISCOVERY_RANGE=${ROS_AUTOMATIC_DISCOVERY_RANGE:-<unset>}"
  ros2 pkg list 2>/dev/null | wc -l | xargs echo "ros2 packages:"
else
  echo "/opt/ros/jazzy missing"
fi

echo
echo "== Gazebo =="
command -v gz >/dev/null && gz sim --version 2>/dev/null | head -3 || echo "gz not on PATH"
gz sim --versions 2>/dev/null | head -5

echo
echo "== renderer (must NOT be llvmpipe) =="
command -v glxinfo >/dev/null && glxinfo -B 2>/dev/null | grep -E 'OpenGL renderer string|Accelerated' \
  || echo "glxinfo unavailable"
echo "GALLIUM_DRIVER=${GALLIUM_DRIVER:-<unset>}"
echo "MESA_D3D12_DEFAULT_ADAPTER_NAME=${MESA_D3D12_DEFAULT_ADAPTER_NAME:-<unset>}"
