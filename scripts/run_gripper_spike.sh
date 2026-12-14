#!/usr/bin/env bash
# Spike item 3 (gripper action interface) and item 4 (five grasp trials).
# Starts the isolated rig, runs the trial script, then stops Gazebo.
set -eo pipefail
source /opt/ros/jazzy/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST

ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"
mkdir -p .tmp

bash scripts/restart_rig.sh
set +e
python3 scripts/spike_gripper_grasp.py
rc=$?
set -e
pkill -9 -f 'gz sim' || true
exit "$rc"
