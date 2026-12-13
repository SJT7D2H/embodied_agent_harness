#!/usr/bin/env bash
# Phase 0 · smoke d — gz_ros2_control in Gazebo: diff-drive and position-controlled cart
set +u
# shellcheck disable=SC1091
source /opt/ros/jazzy/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST

ROOT=/home/sjt/embodied_agent_harness
LOG=$ROOT/docs/gates/phase-0/d_smoke.log
RAW=$ROOT/.tmp/smoke_d_launch.log
P=$ROOT/scripts/smoke_d_ros2_control.py
mkdir -p "$(dirname "$LOG")"
: >"$LOG"

pass=0
fail=0

stop_sim() {
  pkill -INT -f "[g]z sim" 2>/dev/null
  pkill -INT -f "[g]z_ros2_control" 2>/dev/null
  pkill -INT -f "[r]os_gz_sim" 2>/dev/null
  pkill -INT -f "[r]obot_state_publisher" 2>/dev/null
  pkill -INT -f "[s]pawner" 2>/dev/null
  sleep 3
  pkill -KILL -f "[g]z sim" 2>/dev/null
  pkill -KILL -f "[g]z_ros2_control" 2>/dev/null
  sleep 1
}

# wait until one of the given controller names is reported active; raw output goes to /tmp/ctl.out
wait_active() {
  local want="$1" seconds="$2" i
  for i in $(seq 1 "$seconds"); do
    timeout 15 ros2 control list_controllers >/tmp/ctl.out 2>&1
    if grep -Eq "$want.*active|active.*$want" /tmp/ctl.out; then
      echo "-- controllers at t=${i}s --" | tee -a "$LOG"
      cat /tmp/ctl.out | tee -a "$LOG"
      return 0
    fi
    sleep 1
  done
  echo "-- list_controllers never reported an active '$want' in ${seconds}s; last output --" | tee -a "$LOG"
  cat /tmp/ctl.out 2>/dev/null | tee -a "$LOG"
  return 1
}

run_case() {
  local label="$1" mode="$2" wait_for="$3" launch_cmd="$4"
  echo "=== $label ===" | tee -a "$LOG"
  local t0
  t0=$(date +%s)
  stop_sim
  : >"$RAW"
  bash -c "$launch_cmd" >>"$RAW" 2>&1 &
  LPID=$!
  if wait_active "$wait_for" 60; then
    echo "-- probe ($mode) --" | tee -a "$LOG"
    python3 "$P" "$mode" 2>&1 | tee -a "$LOG"
    if grep -q "SMOKE_D_.*=PASS" /tmp/probe.out 2>/dev/null || tail -3 "$LOG" | grep -q "=PASS"; then
      pass=$((pass + 1))
    else
      fail=$((fail + 1))
    fi
  else
    tail -20 "$RAW" | tee -a "$LOG"
    fail=$((fail + 1))
  fi
  echo "-- wall_s=$(( $(date +%s) - t0 ))" | tee -a "$LOG"
  kill -INT "$LPID" 2>/dev/null
  stop_sim
  sleep 2
}

run_case "diff_drive_example: TwistStamped on /diff_drive_base_controller/cmd_vel -> odom" \
  diff_drive "diff_drive_base_controller" \
  "source /opt/ros/jazzy/setup.bash && ros2 launch gz_ros2_control_demos diff_drive_example.launch.py"

run_case "cart_example_position: FollowJointTrajectory -> joint_states" \
  cart "joint_trajectory_controller" \
  "source /opt/ros/jazzy/setup.bash && ros2 launch gz_ros2_control_demos cart_example_position.launch.py gz_args:='-s -r -v 1 empty.sdf'"

echo "-- verdict: pass=$pass fail=$fail --" | tee -a "$LOG"
[ "$fail" -eq 0 ] && echo "SMOKE_D=PASS cases=$pass" || echo "SMOKE_D=FAIL pass=$pass fail=$fail"
