# ADR-003 — Grasp fidelity rung

- **Status:** draft (blocked on spike item 4)
- **Deciders:** project owner (SJT), agent
- **Related:** ADR-002 (robot platform), `docs/contract.md`, `docs/03_Architecture_and_Evaluation.md` §4
- **Evidence:** `docs/gates/phase-0/spike.log`

## Context

The evaluation must distinguish a good grasp from a lucky one. Gazebo can model grasping in
escalating fidelity, and the project defined rungs for that ladder (Phase 1B): *Rung 1* = real
contact physics with friction between finger pads and cube; *Rung 2* = a detachable joint that
attaches at the moment of grasp and detaches on release. Rung 2 keeps failures meaningful (a bad
approach still produces `GRASP_MISS`, a displaced cube still invalidates the latched target) while
removing the instability that makes Rung 1 flaky. Two Gazebo caveats are on record: re-attaching
while the models are in contact is unsupported (attach just before the fingers touch), and a
detachable joint starts attached (detach each cube during reset).

## Decision (provisional)

**Baseline at Rung 2**, with a bounded Rung 1 attempt (8 h timebox) in Phase 1B. If Rung 1 is not
stable inside that box, the benchmark is declared at Rung 2 and the report says so.

## Why this is a draft, not accepted

Spike item 4 — the 5-trial grasp smoke test on the chosen robot — has **not been run**, because the
arm, base and gripper are still three separate demos (ADR-002). Without that number there is no
evidence for how unstable Rung 1 will be on this machine, so the rung cannot be frozen.

## What would change the decision

- Item 4 at ≥ 4/5 with real contact physics → attempt Rung 1 first, Rung 2 as fallback.
- Item 4 below 4/5 → go straight to Rung 2 (the roadmap's rule).
- A Robotiq action interface that proves unreliable in Phase 1A → keep the mimic-joint gripper for
  the benchmark and disclose it.

## Consequences while the draft stands

- `docs/contract.md` keeps the grasp predicate marked "to calibrate".
- Phase 1B cannot start before Phase 1A closes the integration, so this ADR is scheduled for review
  at the end of Phase 1A, not at the end of Phase 0.
