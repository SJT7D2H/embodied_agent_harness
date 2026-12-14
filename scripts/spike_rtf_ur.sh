#!/usr/bin/env bash
# Spike item 5 on the arm scene: UR5e, headless, 120 s wall-clock RTF sample.
set -eo pipefail
source /opt/ros/jazzy/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST

ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
pkill -9 -f 'gz sim' || true
sleep 2

ros2 launch ur_simulation_gz ur_sim_control.launch.py \
  ur_type:=ur5e gazebo_gui:=false launch_rviz:=false \
  > .tmp/ur_rtf.log 2>&1 &
LPID=$!
trap 'kill $LPID 2>/dev/null || true; pkill -9 -f "gz sim" || true' EXIT

sleep 35
python3 scripts/spike_rtf_ur.py
