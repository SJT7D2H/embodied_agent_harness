# Embodied Agent Harness — Learning Roadmap v2 (Detailed Stage Plan)

**Date:** December 3, 2026 · **Status:** proposed execution plan. It replaces `02_Learning_Roadmap.md` for day-to-day work and keeps its spine: one new source of uncertainty per phase, a permanent fixed-plan baseline, explicit gates, and honest denominators.

**Companion documents.** Why the plan changed: `00_Roadmap_Review.md`. Tools, versions and setup commands: `04_Toolchain_and_Workflow.md`. Interface contracts, success predicates and metric definitions stay in `03_Architecture_and_Evaluation.md` unless this plan explicitly changes them.

**Honesty note.** Nothing here has been run on your machines. Package names and commands come from upstream documentation checked on December 3, 2026. Hours, budgets and thresholds are engineering estimates to calibrate on development scenarios, then freeze.

---

## 0. How to use this plan

### 0.1 Rules that keep progress steady

1. **One new source of uncertainty per phase.** A script proves the robot before actions wrap it; a fixed plan proves the executor before a model writes plans.
2. **Spike the riskiest unknown first.** Whether your simulated robot can actually hold a cube is tested in Phase 0, not discovered halfway through Phase 1.
3. **Every gate leaves evidence in the repository** (`docs/gates/phase-N.md`): commands, versions, raw counts, failure explanations, and a short clip labelled with the commit hash.
4. **Timebox exploration.** When a timebox expires, take the documented fallback and record an Architecture Decision Record (ADR). Do not push past a failed gate.
5. **Every defect found at a gate becomes a regression test** (unit test, fake-skill launch test, or simulator scenario).
6. **Keep the scaffolds forever:** the fixed-plan path, the fake skill layer, and the offline planner evaluation set.
7. **Never tune on evaluation scenarios.** From Phase 3 on, development seeds and evaluation seeds are disjoint.
8. **CI must be green before you start the next step.**

### 0.2 Phase template

Each phase below lists: **Goal · Entry criteria · What you will learn · Steps** (each with *Done when*) **· Exit gate · Timebox and fallback · Pitfalls.** Tool details live in `04_Toolchain_and_Workflow.md`.

### 0.3 Effort and indicative calendar

| Phase | Central question | Hours | Weeks at 10 h/week |
| --- | --- | ---: | :---: |
| 0. Environment, robot spike, contract | Can I reproduce a controlled scene with a robot that can grasp? | 12–20 | 1–2 |
| 1. Scene, deterministic skills, observation | Can the robot transfer a cube, and can I prove it independently? | 28–48 | 3–6 |
| 2. Action boundary, fake skills, motion lease | Can a caller supervise, cancel and de-duplicate each skill? | 12–20 | 7–8 |
| 3. Executor, validation, watchdog, evaluation skeleton | Can a fixed plan run unattended and be scored? | 16–26 | 9–10 |
| 4. LLM planner and offline evaluation | Does language produce valid, bounded plans? | 10–16 | 11–12 |
| 5. Recovery, retrieval, takeover (5A/5B/5C) | Is the next action still justified after a fault? Can a human take over safely? | 26–40 | 12–15 |
| 6. Freeze and evaluate | Can I account for every scheduled episode? | 8–14 | 16 |
| 7. Evidence package | Can someone understand and reproduce the claim? | 8–12 | 17 |
| **Total** | | **120–196** | **≈12–20 weeks** |

Plan two to three buffer weeks on top. If you are new to Linux and ROS, add the 20–40 hours the original roadmap suggested. The increase over the original 90–144 hours comes from using the mainstream navigation and manipulation stacks (configuration time), a time-boxed robot spike, tests/CI/fakes, and an offline planner evaluation set. Evaluation infrastructure is not new work; it moves from Phase 6 to Phase 3.

### 0.4 Definition of done (applies to every phase)

- [ ] Code merged to `main` through a pull request; CI green.
- [ ] New pure-Python logic has unit tests; new ROS behaviour has a launch test or a scripted simulator check.
- [ ] Gate evidence file written with raw counts, not only percentages.
- [ ] ADRs written for decisions taken in the phase.
- [ ] A 30–60 s clip recorded and labelled with the commit hash (this becomes Phase 7 footage).
- [ ] Environment manifest updated if any package changed.
- [ ] Risk register (§9.1) reviewed.

---

## 1. Phase 0 — Environment, robot spike, contract, scaffolding (12–20 h)

**Goal.** Prove that the toolchain runs (with GUI and headless) on the machine you will use for timing; choose a robot model that can navigate, plan arm motion and hold a cube; write the experiment contract; set up a repository in which every later step is tested.

**Entry criteria.** Windows 11 with a current Windows-side NVIDIA driver; about 100 GB free SSD; a GitHub account. No LLM API key is needed yet.

**What you will learn.** The WSL 2 resource and graphics model; ROS 2 nodes, topics, services and actions; simulation time; launch files; colcon and rosdep; ros2_control basics; Gazebo worlds, models and system plugins.

### Steps

**0.1 Inventory the host (0.5 h).** Record CPU, RAM, GPU and VRAM, Windows build, NVIDIA driver version and power mode. Choose the *primary machine* on which all reported timing runs will happen (if the laptop cannot hold the RTF band in step 0.5, make the desktop primary).
*Done when* `docs/env/host.md` exists.

**0.2 Configure WSL (1–1.5 h).** Install the Ubuntu release that matches the default stack (24.04 for Jazzy; decision in `04` §3, commands in `04` §5). WSL gives Linux only half of the host RAM by default, so set memory and swap in `.wslconfig`.
*Done when* `wsl -l -v` shows version 2, `free -h` shows the configured memory, and `glxinfo -B` reports the D3D12/NVIDIA renderer rather than `llvmpipe`.

**0.3 Install ROS 2, Gazebo and the stacks (1–2 h).** Follow the official deb instructions, then install `ros_gz`, `gz_ros2_control` and its demos, Nav2 with `nav2_bringup`, MoveIt, `ur_simulation_gz` (used only as a smoke test), `simulation_interfaces`, and the colcon/rosdep/vcstool tools. Export `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` (it replaces `ROS_LOCALHOST_ONLY`, which is deprecated and ignored by newer distributions).
*Done when* the exact commands are recorded in `docs/env/install.md`.

**0.4 Run the smoke tests (2–3 h).**

| # | Smoke test | Proves |
| --- | --- | --- |
| a | Talker/listener | Topics and discovery inside WSL |
| b | Fibonacci action: goal, feedback, result, **cancel** | Action plumbing you will rely on in Phase 2 |
| c | `gz sim shapes.sdf` with GUI; then a world with a GPU lidar, server-only with headless rendering (`04` §5) | WSLg graphics and headless sensor rendering |
| d | `gz_ros2_control` cart and diff-drive demos | ros2_control in simulation |
| e | Nav2 loopback demo (no Gazebo) | Nav2 independent of physics |
| f | UR + MoveIt in Gazebo demo; plan and execute one motion | MoveIt, controllers and Gazebo together |

*Done when* each row has pass/fail, wall time and notes in `docs/gates/phase-0.md`.

**0.5 Robot spike (4–7 h, at most 3 h per candidate).** Try candidates in this order (details in `04` §4):

- **A.** Clearpath platform + Kinova Gen3 Lite + 2F Lite gripper — the most complete vendor-documented option found: Clearpath documents this arm and gripper in Gazebo with MoveIt, and provides Nav2 demos for its platforms; Humble/Jazzy only.
- **B.** Custom: differential-drive base (from the `gz_ros2_control` demo) + UR3e/UR5e + Robotiq 2F-85 — every part is a released package for Jazzy and Lyrical (UR and Robotiq maintain theirs); the integration is your work.
- **C.** Community TIAGo Harmonic port — only if A and B both fail.

Run the same **spike checklist** for each candidate:

1. Base: drive 1 m forward and turn 90° through `cmd_vel`; odometry agrees within a few centimetres.
2. Arm: from a script, plan and execute to two named poses with MoveIt.
3. Gripper: open and close through its action interface.
4. Grasp smoke test, 5 trials: a 4–5 cm, 50–100 g cube; close, lift 5 cm, hold 10 s; record slip. (Teleporting the cube between open fingers is fine for this isolated test.)
5. Headless run of the same scene for 2 minutes; record the real-time factor (RTF).

**Decision rule:** the first candidate that passes items 1–3 and 5 with an acceptable RTF (start with ≥ 0.8 and calibrate) wins. Item 4 does not veto a candidate; it predicts which grasp-fidelity rung (Phase 1B) you will end up on.
*Done when* ADR-001 (ROS distribution) and ADR-002 (robot) are merged, and ADR-003 (grasp fidelity) has a draft with the item-4 result.

**0.6 Repository and CI scaffolding (2–3 h).** Create the layout from `04` §6; add ruff, mypy (pure-Python modules only) and pre-commit; add a GitHub Actions workflow with a lint job and a build-and-test job in a ROS container. Commit one trivial package with one passing test, and a pull-request template that contains the definition-of-done checklist.
*Done when* CI is green on `main`.

**0.7 Experiment contract (0.5–1.5 h).** Write `docs/contract.md` (one page) and `config/scene_registry.yaml`: object IDs, colours, sizes and masses; stations with poses; trays with footprints and support heights; primary and alternate routes; the privileged-observation statement; success predicates copied from `03` §4 and marked "to calibrate"; an explicit out-of-scope list.
*Done when* the contract is reviewed against `03` and committed.

**0.8 Reset check (1–1.5 h).** A script resets the robot and objects to a declared initial state through the simulator-control services (`04` §10) and verifies every pose against tolerance.
*Done when* the log shows 10 consecutive verified resets.

### Exit gate — Phase 0

- All six smoke tests pass on the primary machine.
- The chosen robot passes spike items 1–3 and 5; item 4 result recorded.
- 10/10 verified resets.
- CI green; ADR-001 and ADR-002 merged; ADR-003 drafted.
- Environment manifest v0 recorded (`ros2 doctor --report`, installed ROS package list, Gazebo version, NVIDIA driver, WSL version).

### Timebox and fallback

- WSL graphics or headless sensor rendering still failing after 4 h of debugging → run the simulator on native Ubuntu 24.04 (dual boot on the desktop). You can keep editing from Windows.
- No candidate passes within the 7 h spike budget → take candidate B with base and arm validated separately and make their integration the first task of Phase 1A (+6–10 h). If that stalls too, use the original fallback: a short Cartesian arm with a parallel gripper on a real moving base, disclosed in the report.
- Grasp smoke test below 4/5 on the chosen robot → expect to benchmark at Rung 2 (Phase 1, step 1B.5); still attempt Rung 1 within its timebox.

### Pitfalls

- Workspace on `/mnt/c` (slow I/O). Keep source, builds and logs in the Linux filesystem.
- Two ROS distributions sourced in one shell.
- Simulator starts paused (the Clearpath simulator expects you to press play; headless runs must be unpaused through a service).
- One node without `use_sim_time`.
- `Twist` vs `TwistStamped` disagreement on the velocity path (Jazzy's `diff_drive_controller` requires stamped commands).

---

## 2. Phase 1 — Scene, deterministic skills, observation (28–48 h)

**Goal.** A scripted program (no LLM, no custom actions yet) transfers a named cube from the pickup table into a named tray, and an independent observer can prove it from simulator state.

**Entry criteria.** Phase 0 gate passed.

**What you will learn.** TF2 frames; ros2_control controllers; the MoveIt planning scene and straight-line motion; Nav2 bring-up, localization, costmaps and controllers; Gazebo contact sensors; writing success predicates.

### 1A. Scene, observer, predicates, reset (6–10 h)

1. **World.** `simulation/worlds/transfer_world.sdf`: floor, pickup table, dropoff table, two trays, three cubes, and two corridors (primary and alternate) for the blocked-route scenario. Keep the physics step at 1 ms.
   *Done when* it loads with GUI and headless.
2. **Map.** An occupancy map that matches the world, made once with slam_toolbox or drawn from the known geometry; stored in `simulation/maps/`.
   *Done when* Nav2's map server loads it and the walls line up in RViz.
3. **Ground-truth stream.** Bridge robot and object poses from Gazebo (pose publisher → `ros_gz_bridge`), or poll `GetEntitiesStates`. Add contact sensors on the fingers, and on table and tray surfaces if useful.
   *Done when* `ros2 topic hz` shows a steady rate.
4. **Observer node.** Publishes `Observation` (stamp, monotonic sequence, base pose, object poses, gripper state, held-object estimate, controller status, validity flags) at 10–20 Hz.
   *Done when* the message publishes at a steady rate with a strictly increasing sequence.
5. **Predicates library.** Pure Python with no ROS imports, implementing `03` §4, plus continuous monitors for forbidden contact and carried-object loss that keep first-occurrence timestamps.
   *Done when* unit tests cover the edge cases: a cube suspended above the tray, a cube passing through a tray, a gripper closing on nothing.
6. **Reset and scenario application.** Reset, then set initial object poses from a seed, then verify.
   *Done when* 10/10 resets verify.
7. **Logging utilities.** A JSONL event writer (schema in `04` §8) and a per-episode rosbag2 recorder (MCAP).
   *Done when* a manual episode produces both files.

### 1B. Manipulation with MoveIt 2, base stationary (10–16 h)

1. **Planning scene.** Bring up MoveIt with the vendor configuration and add tables and trays from `scene_registry.yaml` as collision objects.
   *Done when* planned motions visibly avoid them in RViz.
2. **Named poses.** `home`, `transport` (arm tucked inside the base footprint) and a pre-grasp offset template.
3. **Grasp script.** Compute a top-down grasp from the *observed* cube pose relative to the robot, aligned with cube yaw, and add the cube to the planning scene from that observation. Pre-grasp 10 cm above → straight-line approach (Cartesian path or the Pilz LIN planner) → close the gripper (effort-limited if available) → attach the cube to the gripper in the planning scene → lift 5 cm → check the grasp predicate → move to `transport`.
   *Done when* 5/5 succeed from one cube pose.
4. **Place script.** Pre-place above the tray → descend → open → detach in the planning scene → retreat → check the place predicate (released, inside the footprint, supported, settled).
   *Done when* 5/5 succeed.
5. **Grasp-fidelity ladder (ADR-003).**

   | Rung | Mechanism | Allowed in the main benchmark? |
   | --- | --- | --- |
   | 1 | Friction grasp: tune finger and cube collision primitives, friction, contact stiffness, gripper effort and approach speed | Yes |
   | 2 | Geometry-gated attach: a Gazebo `DetachableJoint` attaches the cube only when the observed cube lies inside the gripper's grasp volume at the pre-close width; detach on open | Yes, **if declared** as the benchmark's grasp abstraction in the report and video |
   | 3 | Teleport or weld without a valid approach | No — orchestration tests only |

   Spend at most 8 h tuning Rung 1. Two Rung 2 details to verify on your Gazebo version: the system does not support re-attaching while the two models are in contact (so attach just before the fingers touch), and a detachable joint starts attached, so detach each cube during reset before the robot moves.
   *Done when* ADR-003 records the rung, the trials and the reason.
6. **Generalise.** At least three initial cube poses and both trays.
   *Done when* 10 trials give ≥ 9 successes, each failure explained.

### 1C. Navigation with Nav2 (8–14 h)

1. **Loopback first.** Run Nav2 on your map with the Nav2 loopback simulator (no physics) and a `nav2_simple_commander` script that visits the stations from the registry.
   *Done when* the station loop works without Gazebo.
2. **Move to Gazebo.** Localization (AMCL with a simulated lidar, or ground-truth localization labelled as privileged), a controller (Regulated Pure Pursuit is the simplest start), a footprint that includes the arm in `transport`, and goal tolerances that match the calibrated navigate predicate. Nav2's default goal tolerances are far looser than 5 cm / 5°.
   *Done when* 10 station-to-station runs give ≥ 9 that satisfy the predicate.
3. **Collision monitor.** A stop polygon ahead of the base. It needs a range-sensor source; if headless lidar rendering failed in Phase 0, use a privileged obstacle check inside your skill instead and disclose it.
   *Done when* an obstacle placed ahead causes a stop and the navigation call reports failure within a bounded time.
4. **Routes.** Each station pair has a primary and an alternate corridor, expressed as waypoint lists for `NavigateThroughPoses` (or as a route graph for the Nav2 Route Server, if you prefer). Make sure Nav2 cannot silently detour through the alternate corridor during a primary-route attempt — use route following with the Route Server, or a keepout filter on the inactive corridor. Otherwise the blocked-route fault is recovered by Nav2's planner, not by your harness, and that fault family measures nothing.
   *Done when* both routes are traversable and a blocked primary corridor makes the primary attempt fail instead of detouring.
5. **Nav2's own recoveries (ADR-004).** Restrict its behaviour-tree recoveries to a small bounded set, or disable them, and log its recovery events, so that Nav2's recovery is never credited to your harness.
   *Done when* the configuration and its rationale are committed.

### 1D. Integrated scripted transfer (4–8 h)

1. `scripts/scripted_transfer.py`: navigate(pickup) → grasp → navigate(dropoff, `transport` pose) → place → task predicate.
2. Measure nominal wall time, sim time and RTF for each segment; these numbers set the Phase 3 time budgets.
3. Induce one blocked navigation and one failed grasp; check the error codes and that the robot stops.

### Exit gate — Phase 1

- Ten transfers across several allowed initial poses; ≥ 9 complete as judged by the independent predicates; every failure explained.
- Retention and release verified at the rung recorded in ADR-003.
- Blocked navigation and failed grasp each return a useful error code.
- Duration and RTF table recorded.

A 9/10 gate is a smoke check, not a reliability claim: with 9 successes in 10 trials, the 95% Wilson interval is roughly 60–98%.

### Timebox and fallback

- Rung 1 tuning over 8 h → move to Rung 2.
- Nav2 tuning over 10 h → keep Nav2 for the global motion and implement the last 30–50 cm approach as a simple ground-truth controller inside your skill. Last resort: the original custom waypoint follower behind the same interface.
- Phase 1 passing 60 h → simplify inside the declared bounds (fewer cube poses, slower speeds, larger trays).

### Pitfalls

- Arm outside the footprint while the base moves.
- Forgetting to attach the cube in the MoveIt planning scene, so transport planning collides.
- Changing the physics step to "speed things up".
- Mimic joints in parallel grippers.
- Controllers that never became active after spawn.
- Vendor namespaces on every topic (Clearpath uses them).

---

## 3. Phase 2 — Action boundary, fake skills, motion lease (12–20 h)

**Goal.** Skills become supervised, cancellable and idempotent; a fake skill layer makes everything above them testable without the simulator.

**Entry criteria.** Phase 1 gate passed.

**What you will learn.** Action goal, cancel and accept callbacks; executors and callback groups; QoS; launch testing.

### Steps

1. **Interfaces package.** `harness_interfaces` with actions `NavigateToPoint`, `Grasp`, `Place` (fields per `03` §3) and `RunTask` (goal: task ID, mode `fixed` or `llm`, request text or plan path, scenario ID; feedback: state, step, elapsed time; result: outcome and reason); messages `Observation`, `FaultEvent`, `ExecutorHeartbeat`; services `Lease` and `OperatorCommand`. Error codes as message constants.
   *Done when* it builds and `ros2 interface show` prints each type.
2. **Skill servers.** The goal callback rejects a goal when the server is busy, the motion lease is not held, or preconditions fail. A duplicate (task, step, attempt) returns the cached outcome without moving. The execute callback publishes feedback that carries `observed_state_seq`. The cancel callback accepts, then the server stops: it cancels downstream MoveIt or Nav2 goals, zeroes base velocity and holds the gripper, and returns a result only after a fresh observation confirms the stopped/held state. Use a multi-threaded executor with callback groups; never block inside a callback.
   *Done when* manual tests from the CLI pass.
3. **Lease manager.** A single owner (`autonomy`, `operator` or none) with an epoch number; skill servers check the epoch when accepting a goal and while executing it.
   *Done when* two clients cannot hold the lease at once.
4. **Fake skill servers.** Same interfaces; behaviour per goal scripted from YAML: success, a given error code, a delay, stale feedback, no result, ignored cancel. A companion fake observer publishes synthetic observations consistent with each scripted outcome (including "action said success but the world disagrees"), so postcondition checks work without a simulator.
   *Done when* the launch tests below use them.
5. **Action client.** A script that runs the Phase 1 transfer through the actions in simulation.
6. **Launch tests in CI (with fakes).** Success; failure with a reason; cancel → stopped; duplicate dispatch → no second operation; concurrent goals → the second is rejected; missing server → bounded timeout; stale feedback detected.
   *Done when* CI runs them on every pull request.

### Exit gate — Phase 2

The original gate (each skill succeeds, reports feedback, fails with a reason, cancels with a verified stopped/held state; missing servers and stale feedback end in bounded outcomes; a duplicate dispatch does not start a second physical operation; two conflicting goals cannot control the robot at once) **plus** all launch tests green in CI **plus** 5/5 simulated transfers through the action boundary.

### Timebox and fallback

If cancelling MoveIt or Nav2 internals is unreliable after 4 h, stop at the controller level (hold the trajectory controller; zero the velocity command) and record the limitation.

### Pitfalls

- Waiting on a future inside a callback (deadlock).
- Assuming rclpy's action server rejects concurrent goals by default — you must implement the policy.
- Reentrant callback groups without locks around shared state.

---

## 4. Phase 3 — Executor, validation, watchdog, evaluation skeleton (16–26 h)

**Goal.** A hand-authored plan runs through a deterministic executor, and a batch of such runs can be executed unattended and scored.

**Entry criteria.** Phase 2 gate passed.

**What you will learn.** Explicit transition systems; deadlines on two clocks; supervision of processes; experiment logging.

### Steps

1. **Plan models (Pydantic v2).** Two layers: the model-facing `PlannerOutput` (either a plan or a rejection) and an orchestrator-owned envelope (task ID, scene ID and revision, observation snapshot ID) that the model never writes. Forbid extra fields; at most eight steps; a tagged union on `skill`.
   *Done when* unit tests cover malformed inputs.
2. **Semantic validator.** Entity existence and allowlists from the registry; place only after a grasp of the same object; permitted transport configuration; freshness of the scene snapshot. Each failure returns a structured rejection code.
   *Done when* each rule has a failing test case.
3. **State machine.** Implement the states and routing of `03` §5 as an explicit transition table. An illegal transition raises; every transition emits an event with its cause.
   *Done when* table-driven tests (optionally property-based) pass.
4. **Time policy (ADR-008).** Attempt timeouts in **simulation time** (physical progress slows down with RTF); liveness checks — observation sequence, action feedback, heartbeat — in **monotonic wall time**; the task deadline in wall time, calibrated from the Phase 1 durations (for example twice the slowest nominal transfer plus a recovery allowance). Record RTF for every episode.
5. **Watchdog process.** A separate process that subscribes to the heartbeat, observations and `/clock`, detects stalls, emits `FaultEvent`, and can revoke the lease, lock the base velocity input and pause the simulator. It also publishes `/diagnostics`.
6. **Fixed-plan path.** `plans/fixed/*.json`, run through `RunTask` with `mode=fixed`. Keep it permanently.
7. **Evaluation skeleton.**
   - Scenario manifest schema (YAML; example in `04` §11).
   - Runner: reset → verify → start recording → send `RunTask` → wait with a supervisor timeout → write the terminal record → stop recording.
   - Crash handling: if the executor dies, the runner writes an `INFRASTRUCTURE` terminal record.
   - Metrics module: the five required metrics plus the extras of `03` §7, computed from JSONL.
   - A minimal static HTML report.

   *Done when* a 10-scenario development mini-suite runs unattended with the fake skills and a stub simulator-control adapter (in CI) and in simulation (locally), and the counts reconcile.

### Exit gate — Phase 3

The original gate (a four-step transfer finishes through the executor; an unknown target, a place-before-grasp plan and an exhausted deadline cannot cause unguarded motion; every transition is reconstructible from the log; a successful action response with a false postcondition counts as failure) **plus** a reconciling unattended mini-suite **plus** killing the executor mid-episode produces a runner-written `INFRASTRUCTURE` record.

### Timebox and fallback

If the runner's process supervision becomes a time sink (orphaned processes, hung launches), restart the harness nodes for every episode, keep the simulator, Nav2 and MoveIt alive, and add a "clean slate" check (no stale harness nodes, lease free, simulator unpaused) before each episode.

### Pitfalls

- Planner or service calls blocking executor callbacks.
- Implicit transitions hidden in callbacks.
- Mixing wall and simulation time in one comparison.
- Re-using an observation older than the freshness limit.

---

## 5. Phase 4 — LLM planner and offline evaluation (10–16 h)

**Goal.** Natural language becomes a validated plan or an explicit, bounded rejection; the model's mistakes cannot reach a motion server.

**Entry criteria.** Phase 3 gate passed; an API key for one provider.

**What you will learn.** Structured outputs; grounding; semantic validation; measuring model variability.

### Steps

1. **Provider adapter.** One interface, one implementation using the provider's official SDK with JSON-schema structured output. Record the model ID, generation settings as actually sent, prompt version hash, latency, token usage and the raw response.
   *Done when* unit tests pass with a stub provider.
2. **Provider-facing schema.** Generate it from the Pydantic models, then sanitise it for the provider's supported JSON-Schema subset (for example turn `oneOf` into `anyOf`, and drop length constraints the provider rejects). Inject per-scene `enum` lists for object, station and tray IDs so the model can only name real entities (a request for a missing object must then end in the `reject` branch). The full validation stays local.
   *Done when* the provider accepts the schema and local validation catches a violation of every constraint you removed.
3. **Prompts as files.** `prompts/` holds the system prompt, skill contracts, output rules and a few examples; the scene snapshot is compact JSON. Version and hash every prompt.
4. **Repair and budget.** At most one repair call, which receives the validator's messages; at most two planner calls per task (`03` §5).
   *Done when* a test shows that a second invalid output ends in rejection before any motion.
5. **Concurrency.** Run the planner call in a worker thread or async task with a 20 s deadline; the executor stays responsive and an operator stop cancels the call.
6. **Offline evaluation set** (`evaluation/planner_cases.jsonl`, about 40 development cases): 20 paraphrases across the six task templates, 5 ambiguous requests, 5 unknown or infeasible entities, 5 out-of-scope or prompt-injection requests, 5 stale-scene cases; each case runs through the planner *and* the validator. Metrics: valid-plan rate, exact-plan match, correct-rejection rate, repair usage, latency p50/p95. Run every case 5 times to measure consistency (τ-bench's pass^k idea: the chance that all k runs succeed) — this costs API calls, not simulator time.
   *Done when* the report is committed with the model ID.
7. **Recorded responses for CI.** Save provider responses as fixtures ("cassettes") so CI tests are deterministic and free.
8. **End to end.** Ten development paraphrases in simulation.

### Exit gate — Phase 4

The original gate (ten development paraphrases give a valid executable plan or an explicit bounded rejection; malformed JSON, unknown skills, invented entities, incompatible sequencing and a stale scene are all tested; invalid output never reaches a motion server — assert this with the fake skills) **plus** the offline evaluation report. Because per-scene enums stop the model from emitting invented IDs, inject such plans synthetically after the model to prove the validator still rejects them.

### Timebox and fallback

If structured output for your schema keeps failing on the provider side after 3 h, simplify the provider-facing schema further (flatten the union into one step object with an `enum` skill field and nullable arguments) and rely on local validation; record the change.

### Pitfalls

- Letting the model write IDs, timeouts or retry counts.
- A schema your local validator accepts but the provider rejects (or silently ignores parts of).
- Parameters that differ between model families (some reasoning models reject `temperature`).
- Treating seeds as reproducibility; store raw responses instead.

---

## 6. Phase 5 — Recovery, retrieval, human takeover (26–40 h)

Three sub-phases, each with its own gate. Do them in order.

### 5A. Fault injection and recovery (12–18 h)

1. **Fault injector (evaluation-only node).** Triggers on named execution events (for example `grasp.target_latched`, `navigate.route_started`) and applies the fault through simulator control (`SetEntityState`, `SpawnEntity`) or private skill hooks (approach offset, delayed feedback). It logs trigger, activation, parameters and observed effect to an evaluator-only stream. The executor has no access to it.
2. **Recovery policies as pure functions:** (fault, fresh observation, budgets) → the permitted action set. Cover the table in `03` §5: `NAV_BLOCKED`, `GRASP_MISS`, `OBJECT_SLIP`, `ACTION_TIMEOUT` / `FEEDBACK_STALE`, invalid plan, exhausted budget, unconfirmed stop.
3. **Stop and reconcile.** Cancel → confirm terminal action status → revoke the lease → confirm the stopped/held state from a fresh observation → only then compensate or retry.
4. **Fault lock.** `STOP_UNCONFIRMED` → block motion (lease revoked, base input locked) → pause the simulator → write the terminal record. Leaving the lock requires manual re-initialisation.
5. **Activation checks.** Verify independently that each injected fault actually manifested; record prevention by normal fresh-state handling separately.
6. **Tests.** Unit tests for policies; one fake-skill integration test per fault; at least three development seeds per fault family in simulation.

**Gate 5A.** Every fault family demonstrated on development seeds: detection → confirmed stop → decision → verified outcome; budgets enforced; fault lock exercised.

### 5B. Retrieval and diagnosis (6–10 h)

1. **Corpus (10–20 sections).** Skill contracts; project fault notes with a project prefix (for example `HX-` codes, clearly not vendor codes); robot and driver notes. Unless a document's licence allows copying, store your own paraphrased notes with a source link and revision date.
2. **Index.** Exact fault-code lookup first, then BM25 ranking with SQLite FTS5. Metadata per chunk: document ID, revision hash, chunk ID, fault codes, skills.
3. **Diagnostic record.** Fault, retrieved chunk IDs/hashes/text, an interpretation (deterministic template first; an optional LLM summary off the control path), and the permitted actions — taken from policy, never from retrieved text. Missing or contradictory evidence yields an explicit "unknown".
4. **Retrieval evaluation.** About 20 held-out diagnostic questions; set a recall@3 target *before* measuring.
5. **Injection test.** A planted note such as "raise the retry limit to 10" must change nothing.

**Gate 5B.** Recall@3 reported against the pre-set target; diagnostics show provenance; the injection test passes.

### 5C. Human takeover (8–12 h)

1. **Operator CLI** (`harness-op`): `stop`, `status`, `take`, `jog base`, `skill <approved>`, `resume`, `abort`. `status` shows the active skill, state, elapsed time, remaining budgets and last fault, so it doubles as the demo status panel. Optionally a Foxglove layout with service-call and teleop panels.
2. **Ownership.** Lease hand-over; base jogging through `twist_mux` with operator priority above autonomy, plus a lock whose priority sits *between* the two, so engaging it silences autonomy but not the operator (a fault-lock lock sits above both); arm limited to approved macros (`home`, `transport`, open gripper, retreat). MoveIt Servo jogging is an optional extension.
3. **Resume.** Fresh observation → revalidate the remaining plan (or replan within budget) → continue. Moving an object by hand counts as intervention.
4. **Waiting.** At most 60 s of human wait, inside the task deadline. In unattended runs nobody answers, so the episode aborts after the wait.

**Gate 5C.** Ten stop/resume/abort trials with zero simultaneous-ownership events (checked from the logs); the stale-state-on-resume probe is rejected.

### Exit gate — Phase 5

All three sub-gates, which together cover the original Phase 5 gate.

### Pitfalls

- Calling a snapshot restore "recovery" (it is a trial reset).
- Letting retrieved text widen permissions.
- An injector whose effects the executor can see directly.
- A fault that never manifests being counted as a recovery.

---

## 7. Phase 6 — Freeze and evaluate (8–14 h)

**Goal.** Run the 50-episode main suite and the 5 fail-safe probes under a frozen protocol, and account for every scheduled episode.

1. **Freeze.** Git tag `eval-v1`; environment manifest; model ID; prompt hashes; thresholds; budgets; scenario-manifest hash; primary machine and power mode; accepted RTF band. Write `docs/eval/protocol.md` **before** running anything.
2. **Validate the manifest.** 30 nominal (6 templates × 5 seeds) and 20 fault episodes (4 families × 5) plus 5 fail-safe probes, all on seeds disjoint from development; a static feasibility check (reachability, spacing, route clearance) for every layout, without running the episodes.
3. **Dry run on development scenarios only** (never on evaluation scenarios).
4. **Run** the main suite unattended, then the probes. No silent replacement; any rerun gets a new ID and the original stays.
5. **Analyse.** The five metrics with Wilson 95% intervals; nominal/fault splits; `F_active`, injector activations and verified coverage; failure taxonomy by first cause and terminal outcome; timing (mean, median and p90 over successes; terminal elapsed time over all 50).
6. **Dashboard.** Static HTML: overview, filterable episode table, per-episode timeline, links to the MCAP recordings for replay.
7. **Optional.** The recovery ablation (+100 runs) and an offline comparison of planner models.

**Exit gate.** The original Phase 6 gate: one terminal outcome per scheduled episode including crashes and timeouts, counts reconcile to 50, fault activation coverage visible, no run removed or replaced, at least three traces inspectable from the dashboard.

**Pitfall.** Small samples are wide: if 45 of 50 succeeded, the 95% Wilson interval would be about 79–96%. Report counts and intervals, not just a headline percentage.

---

## 8. Phase 7 — Evidence package (8–12 h)

1. **Report.** The structure from the original roadmap §10, plus three sections: *Deviations from plan*, *ADR summary*, *Threats to validity* (privileged observations, grasp rung, single machine, model nondeterminism).
2. **Video.** The original storyboard; screen capture with OBS Studio; episode IDs visible on screen; speed-ups and cuts labelled; footage from the frozen build only. The gate clips collected since Phase 0 fill most of it.
3. **Reproduction.** One-command entry points (for example `make sim-nominal`, `make sim-fault`, `make metrics`, `make dashboard`); then a fresh-clone test in a clean WSL distribution.
4. **Release.** Tag, changelog, and a licence/attribution file for robot models, meshes and documents.

**Exit gate.** The original Phase 7 gate (a reader can reproduce one nominal task and one failure case, regenerate metrics, and identify the exact build in the video) **plus** a passing fresh-clone reproduction.

---

## 9. Cross-cutting

### 9.1 Risk register (review weekly)

| Risk | Likelihood | Impact | Early signal | Mitigation | Fallback |
| --- | --- | --- | --- | --- | --- |
| Contact grasp unstable in Gazebo | High | High | Spike item 4 below 4/5 | Spike in Phase 0; ladder with 8 h timebox | Rung 2, declared |
| WSL graphics or headless rendering | Medium | High | `llvmpipe`; lidar silent headless | Phase 0 checks; 4 h timebox | Native Ubuntu |
| Mobile manipulator integration overrun | Medium | High | Spike over 3 h per candidate | Vendor-integrated candidate first | Candidate B, then the Cartesian-arm fallback |
| RTF variance causes spurious timeouts | Medium | Medium | RTF below band; timeouts in nominal runs | Sim-time attempt timeouts; RTF logged | Lower load; single machine; restart the simulator every N episodes |
| Nav2 recoveries confound attribution | Medium | Medium | Recoveries in Nav2 logs during fault runs | Bounded or disabled; logged (ADR-004) | Report them as a separate category |
| LLM nondeterminism or provider changes | Medium | Medium | Offline consistency drops | Pin the model ID; store raw responses; cassettes | Freeze an earlier model; report |
| Evaluation infrastructure flakiness | Medium | High | Orphan processes; hung launches | Per-episode harness restart; clean-slate check | Count as `INFRASTRUCTURE`; fix; rerun with new IDs |
| Scope creep | High | Medium | Work outside the current phase | Gates; the postponed list | Cut line (§9.3) |
| Licensing of manuals or meshes | Low | Medium | Copied vendor text in the repo | Project-authored notes plus links | Remove; keep local only |
| API cost, rate limits, outages | Low | Low | Errors or latency spikes | Budgets; caching; a small model for development | Retry outside the episode; record |

### 9.2 ADR backlog

| ADR | Decision | Phase |
| --- | --- | --- |
| 001 | ROS distribution and simulator pairing | 0 |
| 002 | Robot platform | 0 |
| 003 | Grasp fidelity rung | 0 → 1B |
| 004 | Navigation configuration and Nav2 recovery policy | 1C |
| 005 | Executor design (explicit state machine) | 3 |
| 006 | Plan schema, provider and model | 3 → 4 |
| 007 | Retrieval design and corpus policy | 5B |
| 008 | Clock and timeout policy | 3 |
| 009 | Evaluation protocol freeze | 6 |

### 9.3 Cut line and stretch goals

**Minimum version that still meets the brief** (if time runs short): Rung 2 grasping; ground-truth localization; Nav2 near defaults plus the collision monitor; arm macros instead of jogging; CLI-only takeover; BM25-only retrieval; static dashboard; no ablation; one LLM provider.

**Stretch goals, in order of value:** recovery ablation; offline comparison of two planner models; a py_trees or BehaviorTree.CPP variant of the step executor compared against the state machine; a read-only MCP server exposing logs and observations (never motion); a port to Lyrical + Jetty; a second simulator behind the same simulator-control adapter; camera-based perception.

### 9.4 Weekly cadence

- **Start of week:** choose two or three steps (≤ 10 h total) and write their *done when* lines.
- **During the week:** small pull requests; CI green before the next step.
- **End of week:** update the time log (estimate vs actual) and the risk register; record a clip if a step became visible. If a phase is running more than 30% over its upper estimate, apply its timebox rule instead of continuing to tune.

---

## Sources

Checked December 3, 2026. Hours, thresholds and recommendations are the author's engineering judgement; the links establish upstream capabilities and support.

- [ROS 2 Lyrical release and support window](https://discourse.openrobotics.org/t/ros-2-lyrical-luth-released/55021) · [Gazebo ROS pairings](https://gazebosim.org/docs/latest/ros_installation/) · [Gazebo release support dates](https://gazebosim.org/docs/all/releases)
- [Clearpath manipulation in Gazebo (Jazzy)](https://docs.clearpathrobotics.com/docs/ros/tutorials/manipulation/gazebo) · [Clearpath manipulator configuration](https://docs.clearpathrobotics.com/docs/ros/config/yaml/manipulators) · [Clearpath simulator launch arguments](https://docs.clearpathrobotics.com/docs/ros/tutorials/simulator/simulate)
- [UR Gazebo simulation build matrix](https://index.ros.org/r/ur_simulation_gz/) · [Robotiq ROS 2 packages](https://blog.robotiq.com/robotiq-releases-ros-2-packages-for-adaptive-grippers/) · [gz_ros2_control demos](https://control.ros.org/lyrical/doc/gz_ros2_control/doc/index.html)
- [Nav2 loopback simulator](https://docs.ros.org/en/jazzy/p/nav2_loopback_sim) · [Nav2 collision monitor](https://docs.nav2.org/jazzy/configuration_and_development/configuration_guide/core_servers/collision_monitor/) · [Nav2 Route Server](https://index.ros.org/p/nav2_route/)
- [Gazebo DetachableJoint](https://gazebosim.org/api/sim/8/detachablejoints.html) · [Gazebo physics engines](https://gazebosim.org/api/sim/9/physics.html)
- [WSL configuration defaults](https://learn.microsoft.com/en-us/windows/wsl/wsl-config) · [ROS discovery range](https://docs.ros.org/en/jazzy/Tutorials/Advanced/Improved-Dynamic-Discovery.html) · [Jazzy diff_drive_controller migration](https://control.ros.org/master/doc/ros2_controllers/doc/migration/Jazzy.html)
- [Gazebo simulation interfaces](https://gazebosim.org/docs/all/ros2_sim_interfaces/) · [ros_gz_sim Jazzy changelog](https://docs.ros.org/en/jazzy/p/ros_gz_sim/__CHANGELOG.html)
- [τ-bench and pass^k](https://arxiv.org/abs/2406.12045)
