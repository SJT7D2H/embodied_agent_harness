#!/usr/bin/env bash
# Phase 0 · 0.5 robot spike — candidate B (diff-drive base + UR5e arm + parallel gripper)
# Items 1, 2, 3 (mechanism only) and 5 (RTF). Item 4 (grasp) is not run: no assembled arm+gripper yet.
set +u
# shellcheck disable=SC1091
source /opt/ros/jazzy/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST

ROOT=/home/sjt/embodied_agent_harness
LOG=$ROOT/docs/gates/phase-0/spike.log
RAW=$ROOT/.tmp/spike_launch.log
mkdir -p "$(dirname "$LOG")"
: >"$LOG"

stop_all() {
  pkill -INT -f "[g]z sim" 2>/dev/null
  pkill -INT -f "[r]os_gz_sim" 2>/dev/null
  pkill -INT -f "[s]pawner" 2>/dev/null
  pkill -INT -f "[m]ove_group" 2>/dev/null
  pkill -INT -f "[r]obot_state_publisher" 2>/dev/null
  pkill -INT -f "[p]arameter_bridge" 2>/dev/null
  sleep 3
  pkill -KILL -f "[g]z sim" 2>/dev/null
  sleep 1
}

wait_controller() {
  local want="$1" seconds="$2" i
  for i in $(seq 1 "$seconds"); do
    timeout 15 ros2 control list_controllers >/tmp/ctl_spike.out 2>&1
    grep -qE "$want.*active" /tmp/ctl_spike.out && { cat /tmp/ctl_spike.out >>"$LOG"; return 0; }
    sleep 1
  done
  cat /tmp/ctl_spike.out >>"$LOG"
  return 1
}

echo "== robot spike · candidate B · $(date -Is) ==" >>"$LOG"

# ---------------------------------------------------------------- item 1: base
echo "--- item 1: base drive 1 m + 90 deg ---" >>"$LOG"
stop_all
t0=$(date +%s)
ros2 launch gz_ros2_control_demos diff_drive_example.launch.py >>"$RAW" 2>&1 &
LPID=$!
if wait_controller diff_drive_base_controller 60; then
  timeout 120 python3 "$ROOT/scripts/spike_base_drive.py" 2>&1 | tee -a "$LOG"
else
  echo "item1: controller never active" >>"$LOG"
fi
echo "item1_wall_s=$(( $(date +%s) - t0 ))" >>"$LOG"
kill -INT "$LPID" 2>/dev/null
stop_all

# ---------------------------------------------------------------- item 2: arm
echo "--- item 2: two named poses with MoveIt ---" >>"$LOG"
t0=$(date +%s)
ros2 launch ur_simulation_gz ur_sim_moveit.launch.py launch_rviz:=false >>"$RAW" 2>&1 &
LPID=$!
for i in $(seq 1 40); do
  timeout 10 ros2 node list 2>/dev/null | grep -q move_group && break
  sleep 2
done
timeout 300 python3 "$ROOT/scripts/spike_arm_two_poses.py" 2>&1 | tee -a "$LOG"
echo "item2_wall_s=$(( $(date +%s) - t0 ))" >>"$LOG"
kill -INT "$LPID" 2>/dev/null
stop_all

# ---------------------------------------------------------------- item 3: gripper mechanism
echo "--- item 3: gripper open/close (mechanism only) ---" >>"$LOG"
t0=$(date +%s)
ros2 launch gz_ros2_control_demos gripper_mimic_joint_example_position.launch.py \
  gz_args:='-s -r -v 1 empty.sdf' >>"$RAW" 2>&1 &
LPID=$!
if wait_controller gripper_controller 60; then
  timeout 120 python3 "$ROOT/scripts/spike_gripper.py" 2>&1 | tee -a "$LOG"
else
  echo "item3: controller never active" >>"$LOG"
fi
echo "item3_wall_s=$(( $(date +%s) - t0 ))" >>"$LOG"
kill -INT "$LPID" 2>/dev/null
stop_all

# ---------------------------------------------------------------- item 5: RTF, headless
echo "--- item 5: RTF, headless cart scene, 120 s ---" >>"$LOG"
t0=$(date +%s)
ros2 launch gz_ros2_control_demos cart_example_position.launch.py \
  gz_args:='-s -r -v 1 empty.sdf' >>"$RAW" 2>&1 &
LPID=$!
if wait_controller joint_trajectory_controller 60; then
  timeout 200 python3 "$ROOT/scripts/spike_rtf.py" 120 2>&1 | tee -a "$LOG"
fi
echo "item5_wall_s=$(( $(date +%s) - t0 ))" >>"$LOG"
kill -INT "$LPID" 2>/dev/null
stop_all

echo "== spike done ==" >>"$LOG"
grep -E 'SPIKE_ITEM|rtf=' "$LOG"
