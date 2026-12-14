# ADR-003 — Grasp fidelity rung

- **Status:** proposed (owner review at the end of Phase 1A; evidence collected)
- **Deciders:** project owner (SJT), agent
- **Related:** ADR-002 (robot platform), `docs/contract.md`, `docs/03_Architecture_and_Evaluation.md` §4
- **Evidence:** `docs/gates/phase-0/spike_gripper.json` (item 4), `docs/gates/phase-0/spike.log` (items 1–3, 5)

## Context

The evaluation must distinguish a good grasp from a lucky one. Gazebo can model grasping in
escalating fidelity, and the project defined rungs for that ladder (Phase 1B): *Rung 1* = real
contact physics with friction between finger pads and cube; *Rung 2* = a detachable joint that
attaches at the moment of grasp and detaches on release. Rung 2 keeps failures meaningful (a bad
approach still produces `GRASP_MISS`, a displaced cube still invalidates the latched target) while
removing the instability that makes Rung 1 flaky. Two Gazebo caveats are on record: re-attaching
while the models are in contact is unsupported (attach just before the fingers touch), and a
detachable joint starts attached (detach each cube during reset).

## Decision (proposed)

**Rung 1 first**, inside an 8 h timebox in Phase 1B, with Rung 2 as the fallback if contact physics is
not stable inside the box. If the box expires, the benchmark is declared at Rung 2 and the report says
so.

## Why this is proposed, not accepted

Spike item 4 — five grasp trials — now passes 5/5 on the isolated Robotiq-pattern rig: lift
`0.0511–0.0512 m`, hold 10 s, slip `0.0000 m`, with a 45 mm / 80 g cube and `mu=1.0`
(`docs/gates/phase-0/spike_gripper.json`). That clears the roadmap's ≥ 4/5 threshold for attempting
Rung 1 first. What is still unproven is the assembled arm+gripper (Phase 1A): the arm can move the
gripper to the cube, but that has not been demonstrated in one URDF.

## What would change the decision

- Item 4 at ≥ 4/5 with real contact physics → attempt Rung 1 first, Rung 2 as fallback. **This fired: 5/5.**
- Item 4 below 4/5 → go straight to Rung 2 (the roadmap's rule).
- If `FollowJointTrajectory` on the gripper proves unreliable in Phase 1A → keep the mimic-joint
  gripper for the benchmark and disclose it. The vendor `robotiq_controllers/RobotiqActivationController`
  has not been exercised; item 3 used `joint_trajectory_controller` (PF-0-17).
- If the assembled arm cannot place the fingers around the cube repeatably → recalibrate the grasp
  predicate before freezing the rung.

## Consequences while this stays proposed

- `docs/contract.md` keeps the grasp predicate marked "to calibrate".
- Phase 1B cannot start before Phase 1A closes the integration, so this ADR is scheduled for review
  at the end of Phase 1A, not at the end of Phase 0.
