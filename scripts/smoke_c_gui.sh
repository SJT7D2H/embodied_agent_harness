#!/usr/bin/env bash
# Phase 0 · smoke test c-1 — `gz sim` with GUI under WSLg, renderer must not be llvmpipe
# Usage: bash scripts/smoke_c_gui.sh [seconds]
# Prints machine-checkable lines; the visual evidence is the screenshot taken separately.
set -o pipefail
set +u
# shellcheck disable=SC1091
source /opt/ros/jazzy/setup.bash

HOLD_S=${1:-25}
WORLD=/home/sjt/embodied_agent_harness/simulation/worlds/phase0_reset_world.sdf
LOG=/home/sjt/embodied_agent_harness/docs/gates/phase-0/c_gui.log
mkdir -p "$(dirname "$LOG")"

echo "== renderer =="
glxinfo -B 2>/dev/null | grep -E "OpenGL renderer string|Accelerated"

echo "== DISPLAY=$DISPLAY WAYLAND_DISPLAY=$WAYLAND_DISPLAY =="

t0=$SECONDS
gz sim -v 3 "$WORLD" >"$LOG" 2>&1 &
GZ_PID=$!
echo "gz_pid=$GZ_PID"

# wait for the GUI window / server to come up
for i in $(seq 1 "$HOLD_S"); do
  sleep 1
  if gz topic -l 2>/dev/null | grep -q '/clock'; then
    echo "clock_topic_present_after_s=$i"
    break
  fi
done

echo "== topics after startup =="
gz topic -l 2>/dev/null | head -12

echo "== process alive? =="
if kill -0 "$GZ_PID" 2>/dev/null; then echo "gz_alive=yes"; else echo "gz_alive=no"; fi

echo "== stderr head =="
sed -n '1,25p' "$LOG"

kill -TERM "$GZ_PID" 2>/dev/null
sleep 3
kill -KILL "$GZ_PID" 2>/dev/null
echo "gz_wall_s=$((SECONDS - t0))"
echo "GUI_CHECK_DONE"
