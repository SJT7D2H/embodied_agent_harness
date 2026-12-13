#!/usr/bin/env bash
# Phase 0 · smoke test c-2 — server only + headless rendering; the GPU lidar must publish data.
# Usage: bash scripts/smoke_c_headless.sh [seconds]
#
# Passing means: a PointCloudPacked message arrives on /lidar/points with a non-zero width,
# i.e. Ogre2 rendered the scene without a display. Gazebo 8.15 may dump core on SIGTERM during
# shutdown; that is recorded as a note, not a failure, because the data has already been received.
set -o pipefail
set +u
# shellcheck disable=SC1091
source /opt/ros/jazzy/setup.bash

HOLD_S=${1:-30}
WORLD=/home/sjt/embodied_agent_harness/simulation/worlds/phase0_lidar_world.sdf
LOG=/home/sjt/embodied_agent_harness/docs/gates/phase-0/c_headless.log
mkdir -p "$(dirname "$LOG")"

t0=$SECONDS
gz sim -s -r --headless-rendering -v 3 "$WORLD" >"$LOG" 2>&1 &
GZ_PID=$!
echo "gz_pid=$GZ_PID"

for i in $(seq 1 "$HOLD_S"); do
  sleep 1
  if gz topic -l 2>/dev/null | grep -q '/lidar/points'; then
    echo "lidar_points_topic_after_s=$i"
    break
  fi
done

echo "== lidar topics and types =="
gz topic -l -t 2>/dev/null | grep -i lidar

echo "== first /lidar/points message (metadata only) =="
timeout 20 gz topic -e -t /lidar/points -n 1 2>/dev/null | head -c 3000 | grep -E 'stamp|sec:|width|height|point_step|row_step' | head -8

echo "== first /lidar message (metadata only) =="
timeout 20 gz topic -e -t /lidar -n 1 2>/dev/null | head -c 1200 | grep -E 'stamp|frame|width|height' | head -6

kill -TERM "$GZ_PID" 2>/dev/null
sleep 3
kill -KILL "$GZ_PID" 2>/dev/null
wait "$GZ_PID" 2>/dev/null
echo "gz_exit_status=$?"
echo "headless_wall_s=$((SECONDS - t0))"
echo "HEADLESS_CHECK_DONE"
