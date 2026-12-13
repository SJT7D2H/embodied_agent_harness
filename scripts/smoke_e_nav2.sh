#!/usr/bin/env bash
# Phase 0 · smoke e — Nav2 loopback demo (no Gazebo), TB4 variant: lifecycle up + one NavigateToPose
# goal. The shipped tb3 variant never recovers its `map` frame in Jazzy (see PF-0-11).
set +u
# shellcheck disable=SC1091
source /opt/ros/jazzy/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST

ROOT=/home/sjt/embodied_agent_harness
LOG=$ROOT/docs/gates/phase-0/e_smoke.log
RAW=$ROOT/.tmp/smoke_e_launch.log
mkdir -p "$(dirname "$LOG")"
: >"$LOG"
: >"$RAW"

pkill -INT -f "[n]av2" 2>/dev/null
pkill -INT -f "[l]oopback_simulator" 2>/dev/null
sleep 2

t0=$(date +%s)
ros2 launch nav2_bringup tb4_loopback_simulation.launch.py use_rviz:=false >>"$RAW" 2>&1 &
LPID=$!

{
  echo "== smoke e · Nav2 loopback · $(date -Is) =="
  echo "RMW_IMPLEMENTATION=$RMW_IMPLEMENTATION"
} >>"$LOG"

# The loopback simulator only publishes map->odom after it has an initial pose; without it the
# costmaps stay dead and bt_navigator never finishes activation (see PF-0-11).
sleep 8
timeout 10 ros2 topic pub --once /initialpose geometry_msgs/msg/PoseWithCovarianceStamped \
  "{header: {frame_id: map}, pose: {pose: {position: {x: 0.0, y: 0.0, z: 0.0}, orientation: {w: 1.0}}}}" \
  >>"$LOG" 2>&1
echo "-- published /initialpose (0,0,0) --" >>"$LOG"

active=no
for i in $(seq 1 45); do
  state=$(timeout 10 ros2 lifecycle get /bt_navigator 2>&1 | tail -1)
  # "inactive [2]" also contains "active": anchor the match at the start of the line
  if echo "$state" | grep -qE '^active'; then active=yes; break; fi
  sleep 2
done
echo "bt_navigator_state=$state after_s=$(( $(date +%s) - t0 ))" >>"$LOG"

if [ "$active" = no ]; then
  echo "-- still not active, driving the lifecycle transitions by hand --" >>"$LOG"
  timeout 20 ros2 lifecycle set /bt_navigator configure >>"$LOG" 2>&1
  timeout 20 ros2 lifecycle set /bt_navigator activate >>"$LOG" 2>&1
  state=$(timeout 10 ros2 lifecycle get /bt_navigator 2>&1 | tail -1)
  echo "bt_navigator_state_after_manual=$state" >>"$LOG"
  echo "$state" | grep -qE '^active' && active=yes
fi

if [ "$active" = yes ]; then
  echo "-- navigator probe --" >>"$LOG"
  timeout 180 python3 "$ROOT/scripts/smoke_e_nav2_loopback.py" 2>&1 | tee -a /tmp/probe_e.out | tee -a "$LOG"
else
  echo "-- bt_navigator never became active; launch log tail --" >>"$LOG"
  tail -25 "$RAW" >>"$LOG"
fi

elapsed=$(( $(date +%s) - t0 ))
kill -INT "$LPID" 2>/dev/null
sleep 2
pkill -INT -f "[n]av2" 2>/dev/null
pkill -INT -f "[l]oopback_simulator" 2>/dev/null
sleep 2

grep -q "SMOKE_E=PASS" "$LOG" && verdict=PASS || verdict=FAIL
{
  echo "-- verdict: $verdict"
  echo "-- wall_s=$elapsed"
} >>"$LOG"
echo "SMOKE_E=$verdict wall_s=$elapsed"
