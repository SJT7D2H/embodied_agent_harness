#!/usr/bin/env bash
# Phase 0 · smoke f — UR5e + MoveIt + Gazebo: bring the demo up and execute one planned motion
set +u
# shellcheck disable=SC1091
source /opt/ros/jazzy/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST

ROOT=/home/sjt/embodied_agent_harness
LOG=$ROOT/docs/gates/phase-0/f_smoke.log
RAW=$ROOT/.tmp/smoke_f_launch.log
mkdir -p "$(dirname "$LOG")"
: >"$LOG"
: >"$RAW"

pkill -INT -f "[g]z sim" 2>/dev/null
pkill -INT -f "[m]ove_group" 2>/dev/null
pkill -INT -f "[u]r_sim" 2>/dev/null
sleep 2

t0=$(date +%s)
ros2 launch ur_simulation_gz ur_sim_moveit.launch.py launch_rviz:=false >>"$RAW" 2>&1 &
LPID=$!
{
  echo "== smoke f · UR5e + MoveIt + Gazebo · $(date -Is) =="
  echo "RMW_IMPLEMENTATION=$RMW_IMPLEMENTATION"
} >>"$LOG"

# wait for the controllers the arm needs
for i in $(seq 1 60); do
  timeout 12 ros2 control list_controllers >/tmp/ctl_f.out 2>&1
  if grep -qE 'joint_trajectory_controller.*(active|inactive)' /tmp/ctl_f.out; then break; fi
  sleep 2
done
echo "-- controllers after $(( $(date +%s) - t0 ))s --" >>"$LOG"
cat /tmp/ctl_f.out >>"$LOG" 2>&1

# activate the arm controller if the demo left it inactive
if grep -qE 'joint_trajectory_controller.*inactive' /tmp/ctl_f.out; then
  timeout 20 ros2 control set_controller_state joint_trajectory_controller active >>"$LOG" 2>&1
fi

echo "-- move_group --" >>"$LOG"
for i in $(seq 1 40); do
  timeout 10 ros2 node list 2>/dev/null | grep -q move_group && break
  sleep 2
done
timeout 10 ros2 node list 2>/dev/null | grep -E 'move_group|robot_state_publisher' >>"$LOG"

echo "-- probe --" >>"$LOG"
timeout 200 python3 "$ROOT/scripts/smoke_f_ur_moveit.py" 2>&1 | tee -a "$LOG"

echo "-- launch log: errors --" >>"$LOG"
grep -iE 'error|failed|exception|abort' "$RAW" | head -10 >>"$LOG"

elapsed=$(( $(date +%s) - t0 ))
kill -INT "$LPID" 2>/dev/null
sleep 3
pkill -INT -f "[g]z sim" 2>/dev/null
pkill -INT -f "[m]ove_group" 2>/dev/null
sleep 2

grep -q "SMOKE_F=PASS" "$LOG" && verdict=PASS || verdict=FAIL
{
  echo "-- verdict: $verdict"
  echo "-- wall_s=$elapsed"
} >>"$LOG"
echo "SMOKE_F=$verdict wall_s=$elapsed"
