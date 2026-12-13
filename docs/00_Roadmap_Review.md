# Embodied Agent Harness — Review of the Learning Roadmap

**Date:** December 3, 2026 · **Reviews:** `02_Learning_Roadmap.md`, read together with `01_Stack_and_Setup.md` and `03_Architecture_and_Evaluation.md`.
**Outputs of this review:** `02_Learning_Roadmap_v2.md` (the detailed stage-by-stage plan) and `04_Toolchain_and_Workflow.md` (tools, versions, setup and workflow).

Facts were checked against upstream sources on December 3, 2026 (list at the end). Recommendations and estimates are engineering judgement.

---

## 1. Verdict

**The phased plan is sound — keep its spine.** The order is right (a script proves the robot → an action boundary makes it supervisable → a fixed plan proves the executor → a model writes plans → recovery → evaluation). Each phase adds one main source of uncertainty, the gates are concrete, the fixed-plan baseline separates planning defects from execution defects, and the evaluation rules (denominators, verified fault activation, no silent replacement, separate fail-safe probes) are exactly what make a small benchmark credible. Many plans for projects like this skip these things; this one does not.

**As an execution plan, though, it has seven gaps that work against "steady and solid":**

1. The largest technical risk — a simulated mobile manipulator that can actually hold a cube — is discovered late (Phase 1), and its exits (simplify the scene, or switch to a short Cartesian arm) still depend on contact grasping working.
2. It builds bespoke navigation and arm control instead of using the mainstream ROS 2 stacks (Nav2, MoveIt 2), which conflicts with your stated goal and produces throwaway code.
3. The evaluation machinery (runner, manifest, crash records, metrics) is built last, where problems are most expensive.
4. It specifies no engineering scaffolding — tests, CI, a fake skill layer, decision records — which is where steadiness actually comes from.
5. Phase 5 puts three different subsystems behind one gate.
6. Some contract details will bite: which clock governs timeouts, who owns IDs in the plan, and what JSON Schema the LLM providers actually accept.
7. The 90–150 h budget is optimistic once the above is included; I estimate **120–196 h**.

The v2 roadmap keeps every v1 gate and adds the missing pieces.

---

## 2. What to keep exactly as it is

- **One new uncertainty per phase**, and a fixed plan before model-written plans.
- **The fixed-plan path as a permanent diagnostic baseline.**
- **Success as world-state predicates** checked independently of skill results ("a successful action response with a false postcondition is a failure").
- **Explicit stop-and-reconcile semantics**: accepting a cancel request is not the same as stopping.
- **Budgets owned by policy, not by the model**; retrieved text cannot widen permissions.
- **The evaluation design**: 30 nominal + 20 fault episodes, five separate fail-safe probes, `R_ok / F_active` alongside scheduled yield, crashes counted as failures, reruns under new IDs.
- **Honest claims**: privileged simulator observations disclosed; no threshold invented after seeing results.
- **Postponing** vision, local LLMs, behaviour trees and a second simulator until the evidence asks for them.

---

## 3. Recommended changes

### R1. Spike the robot and the grasp in Phase 0

**Problem.** v1's Phase 0 checks base, arm and gripper examples independently; assembly and contact grasping wait for Phase 1. Objects slipping out of simulated grippers is a long-standing Gazebo complaint, and mobile-manipulator integration is the biggest unknown. Finding out in Phase 1 can consume the whole budget.

**Change.** A time-boxed robot spike in Phase 0 (at most 3 h per candidate) with a five-item checklist: base motion, MoveIt motion, gripper action, a 5-trial grasp smoke test, and a headless real-time-factor measurement. Try a vendor-integrated candidate first.

**Evidence.** Clearpath documents a simulated platform with a Kinova Gen3 Lite arm and gripper in Gazebo with MoveIt for Jazzy, and its configuration system supports Franka, Kinova and UR arms with Robotiq grippers. UR's Gazebo simulation and Robotiq's ROS 2 packages are released for both Jazzy and Lyrical. By contrast, TurtleBot3's manipulation package removed its Gazebo simulation in 2025.

**Where:** v2 step 0.5; `04` §4.

### R2. Let the robot choose the distribution — and expect Jazzy

**Problem.** `01` makes Lyrical + Jetty the default and treats Jazzy as the fallback. Upstream does recommend Lyrical for new users, but your critical path is a working mobile manipulator, and the vendor-integrated stacks are on Jazzy.

**Evidence.**
- Clearpath lists Humble and Jazzy as its supported ROS 2 distributions; Franka's current `franka_ros2` release requires Jazzy.
- In the 2025 ROS metrics report, Humble made up 48.53% of downloads and Jazzy 24.45% (Lyrical did not exist yet).
- Isaac Sim 6.2's ROS 2 guide recommends Ubuntu 24.04 with Jazzy — relevant if you later port the harness.
- Gazebo's release page now lists Harmonic support to May 2029, matching Jazzy.
- Lyrical does have the core stacks (Nav2 released for it in August 2026; MoveIt; UR simulation; Robotiq), so a *custom-assembled* robot would work there too.

**Change.** Default to **Jazzy + Harmonic on Ubuntu 24.04**; choose Lyrical + Jetty only if the spike selects the custom robot and you prefer the newer LTS. Record the choice in ADR-001. Never mix the two.

**Where:** `04` §3.

### R3. Use Nav2 and MoveIt 2 from Phase 1, behind your own action boundary

**Problem.** v1 uses a custom waypoint controller and fixed arm trajectories and postpones Nav2 and MoveIt. That conflicts with your mainstream goal, and the custom code is discarded later.

**Change.** Nav2 for navigation (`NavigateThroughPoses` over a primary and an alternate corridor; the collision monitor for stop-on-obstacle; Nav2's own recoveries bounded and logged) and MoveIt 2 for the arm (vendor configuration, planning scene, straight-line approach). Both sit *behind* your `NavigateToPoint`, `Grasp` and `Place` actions, so the harness contract does not change. Develop navigation logic first in Nav2's loopback simulator, which replaces physics for fast tests.

**Trade-off.** About 10–16 h more configuration than bespoke code, in exchange for less custom code, vendor-supported configurations and directly transferable skills. One caution carries over from `03`: Nav2's internal recovery behaviour must never be credited to your harness. A second follows from it: the blocked-route fault only tests your harness if Nav2 cannot quietly detour through the alternate corridor on its own, so use route following (Route Server) or a keepout filter on the inactive corridor.

**Where:** v2 §2 (1B, 1C).

### R4. Make grasp fidelity an explicit ladder with a timebox

**Problem.** `03` allows artificial attachment only as a separate benchmark, and v1's exits when contact grasping fails (simplify the scene, or switch to a Cartesian arm) still require contact grasping for the main benchmark. That can stall the whole project on physics tuning — which is not what the brief asks you to prove.

**Change.**

| Rung | Mechanism | Main benchmark? |
| --- | --- | --- |
| 1 | Friction grasp, at most 8 h of tuning | Yes |
| 2 | Geometry-gated attach (Gazebo `DetachableJoint`) only when the observed cube is inside the grasp volume | Yes, if declared in report and video |
| 3 | Teleport/weld without a valid approach | No — orchestration tests only |

Rung 2 keeps the faults meaningful: a bad approach still produces `GRASP_MISS`, and a displaced cube still invalidates the latched target. Two Gazebo caveats to verify: re-attaching while the models are in contact is not supported, and a detachable joint starts attached.

**Where:** v2 step 1B.5; ADR-003.

### R5. Build the evaluation machinery and a fake skill layer early

**Problem.** The runner, scenario manifest, terminal records and metrics script arrive in Phase 6 — the most expensive moment to discover reset flakiness, orphaned processes or metric bugs.

**Change.** Fake skill servers in Phase 2; the runner, manifest, crash records, metrics module and a minimal report in Phase 3; a 10-scenario mini-suite at every later gate. Phase 6 becomes "freeze and run".

**Why.** Every later phase becomes measurable, and CI can test the executor, planner path and recovery logic without a simulator.

**Where:** v2 §3 and §4.

### R6. Add engineering scaffolding from day one

Repository with a pull-request template that carries the definition of done; ruff, mypy and pre-commit; GitHub Actions (`setup-ros`, `action-ros-ci`) running unit and launch tests against the fakes; recorded LLM responses ("cassettes") so CI is deterministic; ADRs; a gate evidence file and a short clip at every gate. The gate files and clips later become most of your report and video.

**Where:** v2 §0.4 and step 0.6; `04` §7.

### R7. Split Phase 5 into three gated sub-phases

5A fault injection and recovery, 5B retrieval and diagnosis, 5C human takeover. They fail in different ways and need different tests; one combined gate hides which part is unfinished.

**Where:** v2 §6.

### R8. Fix the clock semantics

**Problem.** `03` sets 30 s attempt timeouts and a 180 s deadline but does not say which clock governs attempts. With a real-time factor below 1, a wall-clock attempt timeout can fire on perfectly healthy motion.

**Change.** Attempt timeouts in simulation time; liveness checks (observation sequence, feedback, heartbeat) in monotonic wall time; the task deadline in wall time, calibrated from Phase 1 measurements; RTF recorded per episode and an accepted RTF band declared in the evaluation protocol.

**Where:** v2 Phase 3, step 4; ADR-008.

### R9. Tighten the planner contract

- The orchestrator owns task ID, scene ID and revision; the model no longer echoes them.
- Add an explicit `reject` branch so declining is a structured outcome, not a parse failure.
- Generate a **provider-facing schema** from the Pydantic models and sanitise it. Pydantic's discriminated unions produce `oneOf`, which Anthropic's structured outputs reject (use `anyOf`); Anthropic also rejects array-length constraints such as `maxItems`; OpenAI's strict mode requires every field and `additionalProperties: false`. Enforce all bounds locally.
- Inject per-scene `enum` lists so the model can only name real objects, stations and trays.
- An offline planner evaluation set (~40 cases) run five times each to measure consistency (pass^k), plus cassettes for CI.

**Where:** v2 §5; `04` §9.

### R10. Re-estimate and add a cut line

The revised plan totals **120–196 h** (about 12–20 weeks at 10 h/week, plus buffer). It also defines a minimum version that still satisfies the brief if time runs short (Rung 2 grasping, ground-truth localization, CLI-only takeover, BM25 only, no ablation) and an ordered list of stretch goals.

One calibration note: v1's 9-out-of-10 gates are smoke checks, not reliability claims — 9/10 has a 95% Wilson interval of roughly 60–98%.

**Where:** v2 §0.3 and §9.3.

---

## 4. Fact-check of the three documents

| Where | Claim | Status | Note |
| --- | --- | --- | --- |
| 01 §1 | Gazebo recommends 26.04 + Lyrical + Jetty; previous LTS is 24.04 + Jazzy + Harmonic | ✅ Confirmed | |
| 01 §1 | Lyrical supported to May 2031; Jazzy to May 2029 | ✅ Confirmed | |
| 01 | Simulator support dates | ➕ Add | Gazebo's releases page lists Harmonic to May 2029 and Jetty to May 2031 (older announcements said September 2028 and September 2030) |
| 01 §3 | `mujoco_ros2_control` has Lyrical packages; page partly inconsistent | ✅ Still true | Binary install documented for Lyrical while the support matrix lists Humble, Jazzy, Rolling |
| 01 §3 | MuJoCo 4.0 packaging split | ✅ Confirmed | `mujoco` is a metapackage over `mujoco-core`, `mujoco-studio`, rendering extras |
| 01 §3 | Isaac Sim minimum: RTX 4080, 16 GB VRAM, 32 GB RAM | ✅ Confirmed | |
| 01 §3 | Franka FR3 Gazebo instructions tied to Jazzy | ✅ Consistent | Current `franka_ros2` requires Jazzy; no Lyrical Gazebo bring-up |
| 01 §4 | Lyrical lists Windows 11 as Tier 1; Jetty on Windows is experimental | ✅ Confirmed | |
| 01 §4 | `gz_ros2_control` apt names and cart demo commands | ✅ Confirmed | |
| 01 §4 | Test the viewer under WSLg explicitly | ✅ Sound | Add a renderer check: some setups silently fall back to `llvmpipe` |
| 01 | WSL resources | ➕ Add | WSL gets 50% of host RAM by default; set `.wslconfig` |
| 01 | Discovery settings | ➕ Add | `ROS_LOCALHOST_ONLY` is deprecated (and ignored from Kilted on); use `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` |
| 01 | Velocity commands on Jazzy | ➕ Add | `diff_drive_controller` requires `TwistStamped`; Nav2 on Jazzy defaults to unstamped |
| 02 §2 | Phase estimates total 90–144 h | ✅ Arithmetic correct | Optimistic once tests, CI and mainstream stacks are included |
| 02 §4 | Nav2 `NavigateToPose` offers goals, feedback, results | ✅ Confirmed | Nav2 Lyrical release in August 2026 |
| 02 §9 | Ablation adds 100 executions, 150 total | ✅ Correct | |
| 02 §11 | MoveIt recommends Lyrical Debian packages for beginners | ✅ Confirmed | Jazzy on 24.04 also listed |
| 03 §2 | The model returns task ID and scene IDs | ⚠️ Change | Orchestrator-owned envelope (R9) |
| 03 §2 | Tagged union, at most eight steps | ⚠️ Keep locally | Provider schema subsets differ (R9) |
| 03 §5 | Attempt timeouts with no clock specified | ⚠️ Specify | Simulation time for attempts (R8) |
| 03 §6 | "Claim grounded diagnostics unless…" | ✏️ Wording | Probably meant "claim only grounded diagnostics — not improved recovery — unless an ablation shows it" |
| 03 §7 | Artificial attachment only as a separate benchmark | ⚠️ Change | Grasp ladder (R4) |
| 03 §8 | Action events in recordings | ➕ Add | rosbag2 records actions natively only from Kilted on (with action introspection enabled); on Jazzy, record the hidden feedback/status topics and log goals/results in JSONL |

---

## 5. Old phases → new phases

| v1 phase | v1 hours | v2 phase | v2 hours | What changes |
| --- | ---: | --- | ---: | --- |
| 0 Environment and scope | 6–10 | 0 Environment, robot spike, contract | 12–20 | + robot and grasp spike, repository/CI, ADRs |
| 1 Deterministic skills | 20–32 | 1 Scene, skills, observation (1A–1D) | 28–48 | Nav2 + MoveIt; grasp ladder; observer, predicates and reset first |
| 2 Action boundary | 10–16 | 2 Action boundary, fakes, lease | 12–20 | + fake skill layer, motion lease, launch tests in CI |
| 3 Executor | 10–16 | 3 Executor + evaluation skeleton | 16–26 | + runner, manifest, crash records, metrics (moved from 6) |
| 4 LLM planner | 8–14 | 4 Planner + offline evaluation | 10–16 | + evaluation set, consistency runs, cassettes, schema sanitiser |
| 5 Recovery and takeover | 18–28 | 5A / 5B / 5C | 26–40 | Three gated sub-phases |
| 6 Evaluation | 12–18 | 6 Freeze and evaluate | 8–14 | Infrastructure already exists; freeze, run, analyse |
| 7 Evidence package | 6–10 | 7 Evidence package | 8–12 | + fresh-clone reproduction; clips gathered at every gate |
| **Total** | **90–144** | | **120–196** | |

---

## 6. Edits to make in `01` and `03` so the set stays consistent

**`01_Stack_and_Setup.md`**
- §1: make the default Ubuntu 24.04 + Jazzy + Harmonic (or restate the robot-first rule as the decision procedure) and add the simulator support dates.
- §2: add `.wslconfig` memory and swap guidance.
- §4 Step B: use the Jazzy package list and shell settings from `04` §5, including `ROS_AUTOMATIC_DISCOVERY_RANGE`.
- §4 Step C: add the renderer check, the headless sensor check, the robot spike checklist, and the `TwistStamped` note.

**`03_Architecture_and_Evaluation.md`**
- §2: move task and scene IDs into an orchestrator envelope; add the `reject` branch; note provider schema sanitising and per-scene enums.
- §4: calibrate the navigate tolerance to what grasping actually needs (if grasps are computed from the observed object pose relative to the robot, a few centimetres of base error may be acceptable); note that Nav2's default goal tolerances are far looser than 5 cm / 5°.
- §4 and §7: replace the attachment rule with the grasp ladder.
- §5: state the clock policy and require logging of Nav2's internal recoveries.
- §6: fix the "grounded diagnostics" sentence; keep any LLM diagnosis summary off the control path.
- §7: show Wilson intervals; require disjoint development and evaluation seeds; declare the RTF band; write the protocol document before running; for the blocked-route stratum, require that Nav2 cannot detour on its own.
- §8: adopt the refined repository layout (`harness_skills_fake`, `harness_bringup`, `harness_eval`) and the Jazzy recording note.

---

## 7. Your first week (about 10 h)

1. Set `.wslconfig`, install Ubuntu 24.04 in WSL, and confirm the renderer is not `llvmpipe` (`04` §5).
2. Install the Jazzy stack and run smoke tests a–f (v2 step 0.4).
3. Run the robot spike on candidate A (Clearpath platform + Kinova Gen3 Lite) for at most 3 hours; write down the five checklist results.
4. Create the repository with CI green on a trivial package, and draft ADR-001 and ADR-002.

---

## Sources

Checked December 3, 2026.

- [ROS 2 Lyrical release and support](https://discourse.openrobotics.org/t/ros-2-lyrical-luth-released/55021) · [Gazebo ROS pairings](https://gazebosim.org/docs/latest/ros_installation/) · [Gazebo release support dates](https://gazebosim.org/docs/all/releases) · [Gazebo Jetty on Windows](https://gazebosim.org/docs/jetty/install_windows/)
- [2025 ROS Metrics Report](https://discourse.openrobotics.org/t/2025-ros-metrics-report/52575) · [Isaac Sim 6.2 ROS 2 installation](https://docs.isaacsim.omniverse.nvidia.com/6.2.0/installation/install_ros.html) · [Isaac Sim requirements](https://docs.isaacsim.omniverse.nvidia.com/latest/installation/requirements.html)
- [Clearpath supported components](https://docs.clearpathrobotics.com/docs/ros/supported-components) · [Clearpath manipulation in Gazebo](https://docs.clearpathrobotics.com/docs/ros/tutorials/manipulation/gazebo) · [Clearpath manipulator configuration](https://docs.clearpathrobotics.com/docs/ros/config/yaml/manipulators) · [franka_ros2 releases](https://github.com/frankarobotics/franka_ros2/releases) · [UR Gazebo simulation](https://index.ros.org/r/ur_simulation_gz/) · [Robotiq ROS 2 packages](https://blog.robotiq.com/robotiq-releases-ros-2-packages-for-adaptive-grippers/) · [turtlebot3_manipulation changelog](https://docs.ros.org/en/jazzy/p/turtlebot3_manipulation/__CHANGELOG.html)
- [MoveIt FAQ](https://moveit.ai/documentation/faqs/) · [Nav2 Lyrical release](https://discourse.openrobotics.org/t/nav2-lyrical-release-key-features/57666) · [Nav2 loopback simulator](https://docs.ros.org/en/jazzy/p/nav2_loopback_sim) · [Nav2 TwistStamped notice](https://discourse.openrobotics.org/t/notice-nav2-migrated-to-twiststamped-to-replace-twist-for-cmd-vel-topics/40944) · [Jazzy diff_drive_controller migration](https://control.ros.org/master/doc/ros2_controllers/doc/migration/Jazzy.html)
- [mujoco_ros2_control](https://control.ros.org/lyrical/doc/mujoco_ros2_control/doc/index.html) · [MuJoCo Python packaging](https://mujoco.readthedocs.io/en/stable/python.html) · [gz_ros2_control demos](https://control.ros.org/lyrical/doc/gz_ros2_control/doc/index.html) · [Gazebo DetachableJoint](https://gazebosim.org/api/sim/8/detachablejoints.html) · [Archived Gazebo question on gripper slip](https://answers.gazebosim.org/question/22215/)
- [WSL configuration](https://learn.microsoft.com/en-us/windows/wsl/wsl-config) · [WSLg GPU support for Gazebo](https://discourse.openrobotics.org/t/wslg-with-gpu-support-available-on-latest-version-of-gazebo-garden-and-harmonic/48128) · [ROS PMC minutes on ROS_LOCALHOST_ONLY](https://discourse.openrobotics.org/t/ros-pmc-minutes-for-may-20-2025/43888) · [ROS discovery range](https://docs.ros.org/en/jazzy/Tutorials/Advanced/Improved-Dynamic-Discovery.html)
- [rosbag2 actions recording (Kilted)](https://docs.ros.org/en/kilted/p/rosbag2_test_common/__CHANGELOG.html) · [Anthropic structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) · [Azure OpenAI supported schema subset](https://learn.microsoft.com/azure/ai-foundry/openai/how-to/structured-outputs) · [τ-bench and pass^k](https://arxiv.org/abs/2406.12045)
