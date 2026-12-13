# ADR-002 — Robot platform

- **Status:** accepted (2026-12-14)
- **Deciders:** project owner (SJT), agent
- **Supersedes:** none · **Related:** ADR-001 (ROS distribution), ADR-003 (grasp fidelity)
- **Evidence:** `docs/gates/phase-0/spike.log`, `docs/gates/phase-0.md`, `docs/phase-0/pitfalls.md`

## Context

Phase 1 needs one robot that can (a) navigate between stations, (b) plan and execute arm motion to
named poses, and (c) hold a 4–5 cm, 50–100 g cube. The stack is fixed to ROS 2 Jazzy + Gazebo
Harmonic (`gz`, `ros_gz`) by project constraint, so every candidate has to exist as Jazzy packages.

## Candidates and what `apt-cache policy` said

| Candidate | Packages | Verdict |
| --- | --- | --- |
| **A** Clearpath platform + Kinova Gen3 Lite + 2F Lite | `ros-jazzy-clearpath-simulator` 2.9.6 ✔, `ros-jazzy-clearpath-common` 2.9.19 ✔, but `ros-jazzy-kinova-gen3`, `ros-jazzy-gen3-lite`, `ros-jazzy-clearpath-robot` → `Candidate: none` | **blocked**: the base exists, the arm does not, so items 2–4 cannot be attempted |
| **B** diff-drive base (`gz_ros2_control` demo) + UR5e (`ur_simulation_gz` 2.6.0, `ur_moveit_config` 3.10.0, `ur_robot_driver` 3.10.0) + Robotiq 2F-85 (`robotiq-description` 0.0.1, `robotiq-controllers` 0.0.1) | every part released for Jazzy | **selected**, integration is our work |
| **C** Community TIAGo Harmonic port | not attempted | not needed: B passed |

## Decision

**Candidate B.** Base and arm are accepted as separately validated; their integration (Robotiq 2F-85
mounted on the UR5e, one URDF, one MoveIt config, one `gz_ros2_control` set) becomes the **first task
of Phase 1A**, as the roadmap's own fallback prescribes when no candidate completes the full spike in
the 7 h budget.

## Spike results (2026-12-14, this machine, CycloneDDS)

| Item | Requirement | Result |
| --- | --- | --- |
| 1 | drive 1 m forward, turn 90° through `cmd_vel`, odometry agrees within a few cm | **PASS** — `dx=1.010 m` (target 1.000, error +10 mm), `dyaw=+1.581 rad` (target +1.571, error +11 mrad), yaw drift 0.000 rad; `SPIKE_ITEM1=PASS`, wall 14 s |
| 2 | plan and execute to two named poses with MoveIt | **PASS** — pose A (pan 0.30, lift −0.50, elbow 0.30, wrist_1 −0.50) `error_code=1`, worst joint error 0.0083 rad; pose B (pan 0.60, lift −0.90, elbow 0.40, wrist_1 −1.40, wrist_2 0.30, wrist_3 −0.30) `error_code=1`, worst 0.0099 rad; `SPIKE_ITEM2=PASS` |
| 3 | gripper opens and closes through its action interface | **PARTIAL (mechanism only)** — the released demo gripper (mimic-joint parallel fingers) opens to `right=0.0400 / left=0.0900` and closes to `right=0.0000 / left=0.0500` through `/gripper_controller/commands` (`forward_command_controller`, position interface), mimic offset constant at 0.05 m; `SPIKE_ITEM3=PASS`. The **Robotiq 2F-85 action interface is not integrated yet** → Phase 1A task |
| 4 | grasp smoke test, 5 trials (4–5 cm, 50–100 g cube; close, lift 5 cm, hold 10 s; record slip) | **NOT RUN** — needs the assembled arm+gripper. Consequence recorded in ADR-003 |
| 5 | headless run of the same scene for 2 min, record RTF | **PASS with caveat** — `rtf=1.03` over `sim_s=123.5 / wall_s=120.0` on the headless `gz_ros2_control` cart scene (`gz_args='-s -r -v 1 empty.sdf'`), i.e. above the ≥ 0.8 band. Caveat: `ur_sim_control.launch.py` has **no headless switch**, so the RTF of the arm-carrying scene is not measured yet; the cart scene is the physics+control proxy |

## Consequences

- Reusable, supported pieces: `ur_moveit_config` (SRDF, kinematics, limits), `ur_controllers`
  (`scaled_joint_trajectory_controller`, active in 7 s), `gz_ros2_control` (unchanged).
- Our own work moves to Phase 1A: one robot description combining base + arm + gripper, one
  `ros2_control` block per hardware, a `move_group` config with the mobile base as the planning
  frame, and the Robotiq action interface.
- Known behaviour to design around: a large single joint-space jump from the home pose aborts with
  `error_code=-4` (CONTROL_FAILED) — the harness must send intermediate targets, not one big jump
  (PF-0-13).
- Grasp fidelity stays open; the working assumption is Rung 2 (ADR-003), because item 4 has not been
  measured.

## Rejected alternative, in one line

Candidate A would have given vendor-documented integration, but the Kinova packages simply do not
exist for Jazzy in this apt index, and inventing an arm is more work than integrating a released one.
