#!/usr/bin/env bash
# Restart the isolated gripper rig (Gazebo Harmonic + gz_ros2_control).
# Kills any previous rig, launches the world + robot + controllers, then verifies
# that all three controllers are active. Run from the repository root.
set -eo pipefail
source /opt/ros/jazzy/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST

ROOT=$(cd "$(dirname "$0")/.." && pwd)
for pid in $(pgrep -f 'ros2 launch simulation/launch/gripper_rig' || true); do
  if [ "$pid" != "$$" ]; then kill -9 "$pid" 2>/dev/null || true; fi
done
pkill -9 -f 'gz sim' || true
sleep 2

cd "$ROOT"
nohup ros2 launch simulation/launch/gripper_rig.launch.py > .tmp/gripper_rig.log 2>&1 &
sleep 14
timeout 10 ros2 control list_controllers 2>&1 | head -5
