#!/usr/bin/env bash
# Phase 0 · smoke b — Fibonacci action: goal, feedback, result, cancel
set +u
# shellcheck disable=SC1091
source /opt/ros/jazzy/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST

out="${1:-/home/sjt/embodied_agent_harness/docs/gates/phase-0/b_smoke.log}"
mkdir -p "$(dirname "$out")"
: >"$out"

# bracket trick: the pattern must not match this script's own command line
pkill -f "[f]ibonacci_action_server" 2>/dev/null
sleep 1
t0=$(date +%s)

ros2 run action_tutorials_cpp fibonacci_action_server >/tmp/smoke_b_server.log 2>&1 &
SPID=$!
sleep 4

{
  echo "== smoke b · fibonacci action · $(date -Is) =="
  echo "RMW_IMPLEMENTATION=$RMW_IMPLEMENTATION"
  echo "-- client --"
  python3 /home/sjt/embodied_agent_harness/scripts/smoke_fibonacci_cancel.py
  echo "-- server log --"
  head -6 /tmp/smoke_b_server.log
} >>"$out" 2>&1
rc=$?

kill -INT "$SPID" 2>/dev/null
sleep 1
kill -KILL "$SPID" 2>/dev/null

elapsed=$(( $(date +%s) - t0 ))
grep -q 'SMOKE_B=PASS' "$out" && verdict=PASS || verdict=FAIL
echo "-- verdict: $verdict (client_rc=$rc)" >>"$out"
echo "-- wall_s=$elapsed" >>"$out"
echo "SMOKE_B=$verdict wall_s=$elapsed"
