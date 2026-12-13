# Experiment contract — v0 (Phase 0 draft)

**Status:** proposed 2026-12-14, to be reviewed against `03_Architecture_and_Evaluation.md` in Phase 1A
and frozen before Phase 6. Numbers marked *(to calibrate)* are engineering estimates, not measurements.

**One-sentence contract.** A task request names one object from `config/scene_registry.yaml` and one
tray; the harness must move that object from its pickup table into that tray with a mobile base and a
parallel gripper, and an observer that does not trust the skill servers must be able to prove it from
simulator state.

## 1. Scene

`transfer_world` (registry revision `v0`): one rectangular room, a pickup table and a dropoff table,
two trays on the dropoff table, three cubes on the pickup table, a primary and an alternate corridor.
Object IDs, colours, sizes, masses, station poses and tray footprints are **only** defined in
`config/scene_registry.yaml`; this document does not duplicate them.

## 2. Skills and their world-state meaning

| Skill | Contract (03 §3) |
| --- | --- |
| `navigate_to_point(target_id)` | Base reaches the resolved station pose and stops. |
| `grasp(object_id)` | The named object is lifted and retained by the gripper. |
| `place(object_id, target_id)` | The named object is released inside the named tray and settles. |

The nominal task template used throughout Phase 0–3 is four steps:
`navigate_to_point(pickup_station)` → `grasp(<cube>)` → `navigate_to_point(dropoff_station)` →
`place(<cube>, <tray>)`.

## 3. Success predicates (copied from 03 §4 — all thresholds *to calibrate*)

| Behaviour | Predicate |
| --- | --- |
| Navigate | Base within **5 cm** and **5°** of the target; linear speed below **0.02 m/s** and angular speed below **0.05 rad/s** for **0.5 s**. |
| Grasp | Correct cube lifted at least **3 cm** from its support and retained for **1 s**; object-to-gripper displacement stays within **1 cm**. |
| Place | Object no longer held; footprint inside the tray and bottom supported at the permitted tray height; linear speed below **0.02 m/s** and angular speed below **0.05 rad/s** for **1 s**. |
| Task | Requested object satisfies the final placement predicate, robot is stopped, no forbidden contact or execution invariant was violated, and the deadline is met. |

Support geometry is checked, not only height: **a cube suspended above the tray is not placed**, and
an object that passes through a tray fails. Forbidden contacts, ownership violations and loss of a
carried object are monitored **continuously** (first-occurrence timestamps), because end-of-step
snapshots cannot exclude a transient violation. Ordinary finger/object and object/support contact is
expected and allowed.

The evaluator reads state independently of the skill server's success flag: "action returned
`error_code = 0`" is not evidence, and a gripper closing on empty space fails the grasp predicate.

## 4. Observation and the privileged-state statement

In v1 every observation comes from the simulator: exact entity poses, contact reports and controller
status. That is **privileged state** — a real robot would have to estimate it. The report and video
must disclose this. No perception module is in scope for the main benchmark, and no camera-derived
policy may be claimed from these runs.

Observation contract (`Observation` message): stamp, strictly increasing sequence, base pose,
relevant object poses, gripper state, held-object estimate, controller status, validity flags.
Frame `world`, SI units.

## 5. Reset definition

A reset puts every entity at the pose declared in the registry (`initial_pose`), zeroes velocities,
clears the planning scene and the held-object estimate, and *verifies* the result against
`tolerances.reset` (5 mm, 0.01 rad). A reset that cannot be verified is an infrastructure failure, not
a trial. Resets happen between episodes only and never count as recovery.

## 6. Out of scope (explicit)

- Perception beyond ground-truth simulator state; cameras, VLMs, arbitrary objects.
- Real hardware, real-world safety claims, sim-to-real transfer.
- Autonomous mapping or exploration: the map is given, stations are known.
- Multi-robot coordination, human–robot physical contact, manipulation of deformables or liquids.
- Gazebo Classic, ROS 1, `ign` tooling, the `moveit_commander` Python API (the project uses
  ROS 2 Jazzy + Gazebo Harmonic + MoveIt 2 / `moveit_py` / `pymoveit2` only).
- Any claim of generalisation to new scenes; the benchmark's scope is the declared world.

## 7. What makes a claim valid here

A result is reportable only with: the exact build (commit, environment-manifest hash), the scene
revision, the seed, the terminal record and events of every scheduled episode, and counts with
denominators. A 9/10 gate is a smoke check, not a reliability claim (95 % Wilson interval ≈ 60–98 %).
