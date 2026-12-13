#!/usr/bin/env bash
# Phase 0 · smoke a — topics and discovery inside WSL
# CycloneDDS is used because Fast DDS discovery is dead in this WSL (see pitfalls PF-0-04).
set +u
# shellcheck disable=SC1091
source /opt/ros/jazzy/setup.bash
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST

out="${1:-/home/sjt/embodied_agent_harness/docs/gates/phase-0/a_smoke.log}"
mkdir -p "$(dirname "$out")"
: >"$out"

pkill -x talker 2>/dev/null
sleep 1
t0=$(date +%s)

ros2 run demo_nodes_cpp talker >/tmp/smoke_a_talker.log 2>&1 &
TPID=$!
sleep 3

{
  echo "== smoke a · talker/listener · $(date -Is) =="
  echo "RMW_IMPLEMENTATION=$RMW_IMPLEMENTATION ROS_AUTOMATIC_DISCOVERY_RANGE=$ROS_AUTOMATIC_DISCOVERY_RANGE"
  echo "-- ros2 node list"
  timeout 10 ros2 node list
  echo "-- ros2 topic echo /chatter --once"
  timeout 15 ros2 topic echo /chatter --once
  echo "-- ros2 run demo_nodes_cpp listener (5 s)"
  timeout 5 ros2 run demo_nodes_cpp listener
  echo "-- talker log (first 2 lines)"
  head -2 /tmp/smoke_a_talker.log
} >>"$out" 2>&1

kill -INT "$TPID" 2>/dev/null
sleep 1
kill -KILL "$TPID" 2>/dev/null

got_echo=$(grep -c "Hello World" "$out")
got_listen=$(grep -c "I heard" "$out")
elapsed=$(( $(date +%s) - t0 ))
verdict=PASS
[ "$got_echo" -ge 1 ] && [ "$got_listen" -ge 1 ] || verdict=FAIL
{
  echo "-- verdict: $verdict (echo_lines=$got_echo listener_lines=$got_listen)"
  echo "-- wall_s=$elapsed"
} >>"$out"
echo "SMOKE_A=$verdict echo_lines=$got_echo listener_lines=$got_listen wall_s=$elapsed"
