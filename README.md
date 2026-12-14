# Embodied Agent Harness

[![ci](https://github.com/SJT7D2H/embodied_agent_harness/actions/workflows/ci.yml/badge.svg)](https://github.com/SJT7D2H/embodied_agent_harness/actions/workflows/ci.yml)

A deterministic supervision harness for LLM-planned robot skills in simulation:
one bounded plan → validated → executed by an explicit state machine → verified
against independent world-state predicates → scored from retained evidence.

This repository is built phase by phase from `docs/02_Learning_Roadmap_v2.md`.
Phase 0 (environment, robot spike, contract, scaffolding) is the current state.

## Layout

```text
src/                  ROS 2 packages (colcon workspace)
  harness_core/       pure-Python logic that must be testable without ROS
simulation/           worlds, models, maps, robot overlays (Phase 1)
config/               scene registry, policy and thresholds
docs/                 plan, contract, ADRs, gates, environment records
evaluation/           scenario manifests and planner cases (Phase 3+)
runs/                 immutable episode outputs (git-ignored)
```

## Environment

WSL 2 Ubuntu 24.04 · ROS 2 Jazzy · Gazebo Harmonic · Python 3.12 (system interpreter).
Setup commands and versions: `docs/env/install.md`; host facts: `docs/env/host.md`.

```bash
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install
colcon test && colcon test-result --verbose
```

## Working rules

- One new source of uncertainty per phase; CI green before the next step.
- Every gate leaves evidence in `docs/gates/`.
- Decisions get an ADR in `docs/adr/`.
- Defects found at a gate become regression tests.
- Problems that cost more than three attempts or 15 minutes are recorded in
  `docs/<phase>/pitfalls.md` in the `templates/pitfall.md` format.
- Everything committed to this repository is written in English.
