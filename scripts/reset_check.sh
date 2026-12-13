#!/usr/bin/env bash
# Phase 0 · 0.8 — start the reset world headless and run the 10/10 reset check
set +u
# shellcheck disable=SC1091
source /opt/ros/jazzy/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST

ROOT=/home/sjt/embodied_agent_harness
LOG=$ROOT/docs/gates/phase-0/reset_check.log
RAW=$ROOT/.tmp/reset_sim.log
mkdir -p "$(dirname "$LOG")"
: >"$LOG"
: >"$RAW"

pkill -INT -f "[g]z sim" 2>/dev/null
pkill -INT -f "[p]arameter_bridge" 2>/dev/null
sleep 2

ros2 launch "$ROOT/simulation/launch/phase0_sim.launch.py" >>"$RAW" 2>&1 &
LPID=$!

{
  echo "== reset check · $(date -Is) =="
  echo "world=simulation/worlds/phase0_reset_world.sdf  tolerance=5mm/0.01rad (config/scene_registry.yaml)"
} >>"$LOG"

# wait for the control service to exist before the script starts its own wait
for i in $(seq 1 40); do
  timeout 8 ros2 service list 2>/dev/null | grep -q "world/phase0_reset_world/control" && break
  sleep 2
done

timeout 180 python3 "$ROOT/scripts/reset_check.py" 2>&1 | tee -a "$LOG"

elapsed=$?
kill -INT "$LPID" 2>/dev/null
sleep 2
pkill -INT -f "[g]z sim" 2>/dev/null
pkill -INT -f "[p]arameter_bridge" 2>/dev/null
sleep 1

grep -q "RESET_CHECK=PASS" "$LOG" && verdict=PASS || verdict=FAIL
echo "-- verdict: $verdict (script_rc=$elapsed)" >>"$LOG"
echo "RESET_CHECK=$verdict"
