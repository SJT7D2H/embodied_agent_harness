# Phase 0 · review of the roadmap risk register (`02` §9.1)

Reviewed 2026-12-14, end of Phase 0, against the evidence in `docs/gates/phase-0.md`. The register
itself is not duplicated here; each row is the same risk, in the same order, with what Phase 0
actually showed. Next review: end of Phase 1A (arm integration + arm-scene RTF).

| # | Risk (short) | Phase 0 evidence | Register change |
| --- | --- | --- | --- |
| 1 | Contact grasp unstable in Gazebo | 5/5 on the isolated rig, lift 0.0511–0.0512 m, slip 0.0000 m over 10 s, `mu=1.0`, 45 mm / 80 g cube (`docs/gates/phase-0/spike_gripper.json`) | Likelihood **High → Medium** for the isolated test only. Not yet evidence about contact through a real arm, so the row stays and the mitigation (8 h timebox, declared Rung 2) is unchanged |
| 2 | WSL graphics or headless rendering | GUI renders on `D3D12 (NVIDIA GeForce RTX 4090 D)`; GPU lidar works server-only with `--headless-rendering`; **but** `gz sim` with a GUI aborts in `QSGRenderLoop::handleContextCreationFailure` on the UR5e scene (PF-0-28) | Split: rendering *works*, Qt Quick window creation is the residual hazard. Any GUI-dependent step must have a headless path; noted for every later phase |
| 3 | Mobile manipulator integration overrun | Realised, and taken deliberately: base, arm and gripper were validated separately and the integration moved to Phase 1A, which is exactly the candidate-B fallback | Likelihood **Medium → High**. The +6–10 h is now a costed item at the head of Phase 1A, not a surprise |
| 4 | RTF variance causes spurious timeouts | Base scene `rtf=1.03` over 120 s, i.e. above the 0.8 band with margin; arm scene unmeasurable (PF-0-24, PF-0-28) | Unchanged. The band holds where it can be measured; the mitigation (sim-time attempt timeouts, RTF logged) stays and becomes mandatory once the arm runs |
| 5 | Nav2 recoveries confound attribution | Not exercised yet; nothing in Phase 0 touches Nav2 recovery behaviour | Unchanged, and still Phase 1C's ADR-004 (the roadmap-reserved number) |
| 6 | LLM nondeterminism or provider changes | Not exercised yet; no API key in Phase 0 | Unchanged; Phase 4 |
| 7 | Evaluation infrastructure flakiness | Early signal already seen: `gz sim` survived as an orphan after two crashes; smoke test c's teardown exits 139; every rig script therefore starts with `pkill -9 -f 'gz sim'` (PF-0-06, PF-0-24) | Likelihood confirmed **High**. The clean-slate `pkill` pattern is now in `scripts/restart_rig.sh` and must be inherited by the episode runner in Phase 3 |
| 8 | Scope creep | Phase 0 held its own steps; two unplanned items were taken because the gate needed them (publishing path, arm crash triage) and both are recorded as ADR-010 and PF-0-24/28 | Unchanged. Both were inside the phase's stated goal ("a repository in which every later step is tested") |
| 9 | Licensing of manuals or meshes | Repository is English-only and contains project-authored text plus links; no vendor manual text or mesh files were committed | Unchanged |
| 10 | API cost, rate limits, outages | No paid API is used in Phase 0 | Unchanged; Phase 4 |

## What this review changes for Phase 1

- Row 3 is now a **scheduled** task, not a risk: arm integration is 1A's first item, with the 8 h
  grasp timebox (ADR-003) running inside it.
- Row 2 adds a rule: any step that needs the GUI must also have a headless path, because the Qt Quick
  abort (PF-0-28) can take the whole server down.
- Row 7 adds a rule: the episode runner starts from a guaranteed-clean process table, as the rig
  scripts already do.