# Embodied Agent Harness — Mainstream Toolchain and Daily Workflow

**Date:** December 3, 2026 · **Purpose:** pin down *which* tools to use at each layer, *why they count as mainstream*, and *how* to work with them day to day, so that every phase of `02_Learning_Roadmap_v2.md` runs on a well-trodden path.

Companion documents: `00_Roadmap_Review.md` (why things changed), `02_Learning_Roadmap_v2.md` (what to do, in order), `03_Architecture_and_Evaluation.md` (contracts and metrics). Commands below come from upstream documentation; they have not been run on your hardware.

---

## 1. What "mainstream" means in this document

There is no industry census of robotics toolchains, so "mainstream" here means a tool meets most of these tests:

1. **Upstream-recommended or official** for the ROS 2 / Gazebo generation in use.
2. **Measured adoption** where a measurement exists (for example the annual ROS metrics report).
3. **Vendor-maintained** packages or examples exist for real robots.
4. **A standard interface** rather than a one-off: something you could swap an implementation behind.
5. **Documented and supported for the whole project window** (support dates past mid-2027).

Where a choice is judgement rather than evidence, the table says so.

---

## 2. The stack at a glance

| Layer | Choice | Why it counts as mainstream | Alternative / when to switch |
| --- | --- | --- | --- |
| Host and editor | Windows 11 + WSL 2 + VS Code (WSL remote) | Keeps your desktop workflow; the Gazebo team reported that recent Garden/Harmonic builds no longer need forced software rendering under WSLg (tested on Ubuntu 22.04 — verify 24.04 in Phase 0) | Native Ubuntu if graphics or headless sensors fail in Phase 0 |
| OS | Ubuntu 24.04 LTS | Tier 1 platform for Jazzy | Ubuntu 26.04 with Lyrical |
| ROS | **ROS 2 Jazzy** (LTS, to May 2029) | Second most downloaded distribution in the 2025 ROS metrics report (24.45% of downloads; Humble 48.53%); the vendor mobile-manipulator stacks found target it; Isaac Sim 6.2 recommends Ubuntu 24.04 + Jazzy | **Lyrical** (LTS, to May 2031), the upstream recommendation for new users — see §3 |
| Simulator | **Gazebo Harmonic** (support to May 2029) | Official pairing for Jazzy | Gazebo Jetty with Lyrical; MuJoCo or Isaac Sim only as a later portability experiment |
| ROS ↔ simulator | `ros_gz` (bridge, launch), `gz_ros2_control` | Official integration packages | — |
| Simulator control | **`simulation_interfaces`** services (reset, entity state, spawn/delete, pause/step) | A ROS 2 standard implemented by Gazebo (backported to Jazzy in `ros_gz_sim`), Isaac Sim and O3DE | `ros_gz_interfaces` services (`ControlWorld`, `SetEntityPose`, `SpawnEntity`, `DeleteEntity`) |
| Low-level control | ros2_control: joint trajectory, diff drive, parallel gripper controllers | The standard ROS 2 control framework | — |
| Navigation | **Nav2**: `NavigateToPose` / `NavigateThroughPoses`, collision monitor, `nav2_simple_commander`, loopback simulator | The de facto ROS 2 navigation stack; Lyrical release shipped August 2026 | Route Server for graph routes; a custom waypoint follower only as a fallback |
| Manipulation | **MoveIt 2** (`moveit_py` or `pymoveit2`; Pilz LIN for straight approaches) | MoveIt recommends its Debian packages on the current LTS releases | Pre-computed joint waypoints only as a fallback |
| Velocity arbitration | `twist_mux` + `teleop_twist_keyboard` | The standard ROS pattern for prioritising teleop over autonomy; `TwistStamped` supported since 4.4.0 | — |
| Harness runtime | The distribution's Python (3.12 on Ubuntu 24.04), `rclpy`, explicit state machine | Judgement: most transparent for safety-relevant modes | A py_trees or BehaviorTree.CPP variant as a stretch comparison |
| Plan schema | Pydantic v2 | The common way to define JSON schemas in Python; LLM SDKs accept Pydantic models | — |
| LLM access | The provider's official SDK + JSON-schema structured outputs | OpenAI, Anthropic and Google all offer schema-constrained output | An OpenAI-compatible endpoint (vLLM, Ollama) for a later local-model experiment |
| Retrieval | Exact fault-code lookup + BM25 in SQLite FTS5 | Judgement: no extra service for a 10–20 document corpus | Add embeddings only if the retrieval evaluation shows lexical misses |
| Logs | JSONL (harness events) + rosbag2 with MCAP (robot data) | MCAP has been the rosbag2 default since Iron | — |
| Visualisation | RViz2 (live); Foxglove (replay; free plan has 3 users and 10 GB) | Both widely used; ROS docs include a Foxglove guide | Lichtblick (MPL-2.0 fork of Foxglove Studio) if you want fully open source |
| Health | `diagnostic_updater` / `diagnostic_aggregator` | ROS standard health reporting | — |
| Tests | pytest, `launch_testing` / `launch_pytest`, `colcon test` | ROS standard | `hypothesis` for property-based tests of the state machine |
| CI | GitHub Actions + `ros-tooling/setup-ros@v0.7` + `action-ros-ci` | Maintained by the ROS Tooling Working Group | — |
| Code quality | ruff, mypy (pure-Python modules), pre-commit | Mainstream Python tooling | — |
| Evaluation output | pandas + static HTML dashboard; Wilson intervals | Judgement: regenerable and shareable (GitHub Pages) | Streamlit for exploration during development |
| Docs, video | Markdown + Mermaid + ADRs; Pandoc for PDF; OBS Studio for capture | Mainstream | Gazebo's built-in video recorder |

---

## 3. ADR-001 draft — ROS distribution and simulator pairing

| Criterion | Jazzy + Harmonic on 24.04 | Lyrical + Jetty on 26.04 |
| --- | --- | --- |
| Support window | Jazzy to May 2029; Harmonic to May 2029 | Lyrical to May 2031; Jetty to May 2031 |
| Upstream recommendation | Documented previous-LTS option | Recommended for new users by Gazebo and MoveIt |
| Measured adoption | 24.45% of ROS downloads (2025 ROS metrics report) | Released May 2026; no comparable figure yet |
| Vendor mobile-manipulator simulations | Clearpath (Humble/Jazzy), Franka (requires Jazzy), community TIAGo port | None found; custom assembly from UR + Robotiq + a demo base |
| Nav2 / MoveIt binaries | Yes / yes | Yes (Nav2 Lyrical, August 2026) / yes |
| rosbag2 action recording | Not built in: record the hidden action feedback/status topics and log goals/results yourself | Built in since Kilted (enable action introspection) |
| `cmd_vel` stamping | Nav2 defaults to unstamped; `diff_drive_controller` requires stamped → set `enable_stamped_cmd_vel: true` | Nav2 moved to stamped by default after Jazzy (verify) |

**Proposed decision.** Use **Jazzy + Harmonic on Ubuntu 24.04** unless the Phase 0 spike selects the custom robot (candidate B) *and* you prefer the newer LTS. Both are mainstream; mixing them is not. The harness code (Python, custom interfaces) is distribution-agnostic, so a later port is a contained task.

---

## 4. ADR-002 draft — robot candidates for the Phase 0 spike

| Candidate | Base / arm / gripper | Distros | What the vendor maintains | What you build | Main risk |
| --- | --- | --- | --- | --- | --- |
| **A** | Clearpath platform (the documented example uses an A200) + Kinova Gen3 Lite + 2F Lite | Humble, Jazzy | Gazebo simulation, MoveIt launch, Nav2 demos (2D-lidar based), `robot.yaml` generator | Your world, objects and harness | Heavy stack and namespaces; finger-contact quality unknown until tested; the launch file finds worlds by name in its own package, so either make your world discoverable on the resource path or spawn tables and cubes into the default world |
| **A′** | Clearpath platform + UR5e or Franka + Robotiq 2F-85 | Jazzy | Configuration support (simulation behaviour must be verified) | Same as A | Same as A |
| **B** | Diff-drive base (from the `gz_ros2_control` demo) + UR3e/UR5e + Robotiq 2F-85 | Jazzy, Lyrical | UR Gazebo simulation and MoveIt config; Robotiq description and controllers; diff-drive demo | URDF composition, ros2_control and MoveIt configuration (MoveIt Setup Assistant), Nav2 configuration | Integration effort (budget +6–10 h) |
| **C** | TIAGo, community Harmonic port (EasyNav playground) | Jazzy and later | Community-maintained world and robot description | Arm/gripper control and MoveIt setup as needed | Maturity of arm and gripper control unknown |
| D | Franka mobile FR3 Duo Gazebo example | Jazzy | Franka's Gazebo bring-up | Single-task use of a dual-arm robot | Dual-arm complexity |
| ✗ | TurtleBot3 + OpenMANIPULATOR-X | Jazzy | — | — | Gazebo simulation was removed from `turtlebot3_manipulation` in 2025 |

Spike checklist and decision rule: `02_Learning_Roadmap_v2.md` step 0.5. Score each candidate on: checklist pass/fail, grasp smoke result, RTF, hours spent, and quality of documentation.

---

## 5. Environment setup — changes to `01_Stack_and_Setup.md`

Keep `01`'s sequence; apply these deltas.

**WSL resources.** WSL takes 50% of host RAM by default. Edit `%UserProfile%\.wslconfig`, then run `wsl --shutdown`:

```ini
[wsl2]
memory=24GB   # example for a 32 GB host; leave at least 6–8 GB for Windows
swap=16GB
```

**Distribution.** For the Jazzy stack:

```powershell
wsl --update
wsl --list --online
wsl --install -d Ubuntu-24.04
wsl -l -v
```

**Graphics check** (inside Ubuntu). Expect a D3D12/NVIDIA renderer, not `llvmpipe`:

```bash
sudo apt install -y mesa-utils
glxinfo -B | grep -i "renderer"
```

**Packages** (after the official Jazzy deb setup):

```bash
sudo apt install -y ros-jazzy-desktop ros-jazzy-ros-gz \
  ros-jazzy-gz-ros2-control ros-jazzy-gz-ros2-control-demos \
  ros-jazzy-navigation2 ros-jazzy-nav2-bringup ros-jazzy-nav2-loopback-sim \
  ros-jazzy-moveit ros-jazzy-ur-simulation-gz ros-jazzy-simulation-interfaces \
  ros-jazzy-twist-mux ros-jazzy-teleop-twist-keyboard ros-jazzy-foxglove-bridge \
  python3-colcon-common-extensions python3-rosdep python3-vcstool
```

For candidate A, follow Clearpath's Jazzy simulator installation page instead of guessing package names.

**Shell environment** (`~/.bashrc`):

```bash
source /opt/ros/jazzy/setup.bash
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST   # replaces the deprecated ROS_LOCALHOST_ONLY
```

**Headless sensor check.** Run a world that contains a GPU lidar with the server only and headless rendering, then confirm the lidar topic publishes (`gz topic -l`, `gz topic -e`). If it does not, decide in Phase 0 between native Ubuntu and privileged obstacle detection.

```bash
gz sim -s -r --headless-rendering <world_with_gpu_lidar>.sdf
```

**Python dependencies without breaking ROS.** Use the distribution's Python with a virtual environment that can still see the apt-installed ROS packages, and build with colcon *from* that environment:

```bash
sudo apt install -y python3-venv
python3 -m venv --system-site-packages ~/venvs/harness
source /opt/ros/jazzy/setup.bash
source ~/venvs/harness/bin/activate
pip install -c constraints.txt "pydantic>=2" <provider-sdk>
python -m colcon build --symlink-install
```

Pin `numpy` in `constraints.txt` to the version apt installed (`python3 -c "import numpy; print(numpy.__version__)"`) so pip never shadows it. If the venv lives inside the workspace, add an empty `COLCON_IGNORE` file to it.

**One velocity convention.** On Jazzy, make every node on the `cmd_vel` path agree on `TwistStamped`: `diff_drive_controller` requires it, Nav2 needs `enable_stamped_cmd_vel: true`, and `twist_mux` needs its stamped option.

---

## 6. Repository layout

A refinement of `03` §8: code that needs `rclpy` lives in ROS packages under `src/` so that colcon builds and tests it; data lives at the top level.

```text
embodied-harness/
├── src/
│   ├── harness_interfaces/   # actions, messages, services, error-code constants
│   ├── harness_skills/       # NavigateToPoint / Grasp / Place servers, simulator adapter
│   ├── harness_skills_fake/  # scripted fake servers for tests and CI
│   ├── harness_core/         # plan models, validator, executor, watchdog, lease, planner adapter, retrieval
│   ├── harness_bringup/      # launch files and parameters (sim, nav, moveit, harness, eval)
│   └── harness_eval/         # runner, fault injector, metrics, dashboard generator
├── simulation/               # worlds, models, maps, robot overlays
├── config/                   # scene_registry.yaml, policy.yaml, thresholds.yaml
├── prompts/                  # versioned prompt files
├── knowledge/                # retrieval corpus + source links and licence notes
├── evaluation/               # scenario manifests, planner_cases.jsonl, cassettes/
├── runs/                     # immutable outputs (git-ignored; archive separately)
├── dashboard/                # generated static site
├── docs/                     # contract, adr/, gates/, env/, eval/, report/
└── .github/workflows/ci.yml
```

Launch structure: keep `sim`, `nav` and `moveit` launches alive across episodes (slow to start); restart the `harness` launch per episode (cheap; avoids state leakage).

---

## 7. Engineering workflow

### 7.1 Branches, commits, reviews

Trunk-based: one short-lived branch and one pull request per roadmap step; squash-merge when CI is green; the PR template holds the definition-of-done checklist. Even working alone, open the PR — it is your audit trail and it triggers CI.

### 7.2 Pre-commit

```yaml
# .pre-commit-config.yaml — pin current versions when you create it
repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: <pinned>
    hooks:
      - id: ruff
      - id: ruff-format
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: <pinned>
    hooks:
      - id: mypy
        files: ^src/harness_core/harness_core/(plan|validate|policy|metrics|retrieval)/
        additional_dependencies: ["pydantic>=2"]
```

Run mypy only on modules without `rclpy` imports; that is where type errors matter most and stubs are complete.

### 7.3 CI workflow

```yaml
# .github/workflows/ci.yml
name: ci
on: [push, pull_request]
jobs:
  lint:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v5
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install pre-commit
      - run: pre-commit run --all-files      # ruff + mypy, same hooks as locally
  build-test:
    runs-on: ubuntu-latest
    container: { image: "ubuntu:noble" }
    steps:
      - uses: ros-tooling/setup-ros@v0.7
        with: { required-ros-distributions: jazzy }
      - uses: actions/checkout@v5
      # Throwaway CI container only — never use --break-system-packages on your workstation.
      - run: apt-get update && apt-get install -y python3-pip && pip3 install --break-system-packages -r requirements-ci.txt
      - uses: ros-tooling/action-ros-ci@v0.4
        with:
          target-ros2-distro: jazzy
          package-name: harness_interfaces harness_core harness_skills_fake harness_eval
```

`requirements-ci.txt` holds the pip-only dependencies (Pydantic v2, the provider SDK). Do not rely on rosdep's apt package for Pydantic without checking its major version. CI never starts Gazebo or calls an LLM: simulator scenarios run locally at each gate, and LLM behaviour is replayed from recorded responses stored as JSON fixtures keyed by case ID and prompt hash.

### 7.4 Test pyramid

| Level | Scope | Tool | Runs where | When |
| --- | --- | --- | --- | --- |
| Unit | Plan models, validator, predicates, policies, metrics, retrieval ranking | pytest (+ hypothesis) | CI | Every PR |
| Component | Executor + fake skills + lease + watchdog | `launch_testing` / `launch_pytest` | CI | Every PR |
| Planner, recorded | Planner adapter against stored responses | pytest + cassettes | CI | Every PR |
| Planner, live | Offline evaluation set against the real API | Script | Local | On prompt or model change |
| Simulator scenario | Mini-suite on development seeds | Runner | Local | Each gate; before freeze |
| Evaluation | 50 + 5 frozen episodes | Runner | Primary machine | Phase 6 only |

### 7.5 Gate evidence template

```markdown
# Phase N gate — YYYY-MM-DD — commit <hash>
Machine: <primary> · Power: <plugged / mode> · RTF band: <min–max>

| Check | Command or script | Result (raw counts) | Notes |
| --- | --- | --- | --- |

Failures: <episode id> — first cause — explanation — test added
Clip: <path>
Decision: PASS | FAIL → fallback <which>
```

### 7.6 ADR template

```markdown
# ADR-00X: <title>
Date · Status: proposed | accepted | superseded by ADR-00Y
## Context
## Options considered
## Decision
## Evidence (links to gate files and measurements)
## Consequences (what becomes easier or harder; what the report must disclose)
```

---

## 8. Runtime observability

### 8.1 Harness events (JSONL, one file per episode)

| Field | Meaning |
| --- | --- |
| `schema_version` | Event schema version |
| `run_id`, `episode_id`, `scenario_id`, `task_id` | Identity |
| `seq` | Strictly increasing event number within the episode |
| `t_mono_s`, `t_wall`, `t_sim_s` | Monotonic seconds since acceptance; ISO wall time; simulation time |
| `source` | `executor`, `skill:<name>`, `watchdog`, `planner`, `retrieval`, `operator`, `runner` |
| `event` | For example `state_transition`, `dispatch`, `feedback`, `result`, `postcondition_failed`, `fault`, `lease_change`, `plan_raw`, `plan_validated`, `retrieval_result`, `terminal` |
| `state_from`, `state_to` | For transitions |
| `step_id`, `attempt_id`, `action_goal_id` | Dispatch identity |
| `fault_code`, `obs_seq` | Fault, and the observation the decision used |
| `payload` | Event-specific object |

The fault injector writes to a separate `injector.jsonl` that only the evaluator reads.

### 8.2 Terminal record (`terminal.json`)

Outcome (`SUCCESS`, `FAILURE`, `ABORTED`, `FAULT_LOCK`, `INFRASTRUCTURE`); terminal reason; first-cause class and later faults; interventions requested and performed; planner calls; recovery episodes; retries; timing (accepted, ended, wall seconds, sim seconds, mean RTF); final predicates; fault scheduled / injector fired / manifestation verified; build identity (commit, environment-manifest hash, prompt hash, model ID).

### 8.3 Robot data (rosbag2, MCAP)

One bag per episode under `runs/<run_id>/<episode_id>/bag`. Record `/tf`, `/tf_static`, joint states, odometry, the observation topic, `/diagnostics`, fault events, executor heartbeat, Nav2's `behavior_tree_log`, collision-monitor state, the velocity mux inputs and output, and finger contacts. On Jazzy, add `--include-hidden-topics` to capture action feedback and status topics; on Lyrical, rosbag2 can record actions directly once action introspection is enabled on your servers and clients. Do not commit bags to git; commit JSONL, terminal records and summaries.

### 8.4 Viewing and health

RViz2 for live work. Foxglove (or Lichtblick) to replay MCAP alongside the dashboard; `foxglove_bridge` for a live browser view. The watchdog publishes `/diagnostics` through `diagnostic_updater`; `diagnostic_aggregator` gives one health view. Record RTF per episode from `/clock` versus wall time.

---

## 9. LLM integration details

### 9.1 Adapter interface

```python
from typing import Protocol


class Planner(Protocol):
    def plan(self, request: str, scene: "SceneSnapshot", deadline_s: float) -> "PlannerResult":
        """Return raw response, parsed PlannerOutput or error, model ID, settings sent,
        prompt hash, latency, and token usage. Never raises on model errors."""
```

### 9.2 Model-facing schema (the model never writes IDs it does not own)

```python
from typing import Annotated, Literal, Union
from pydantic import BaseModel, ConfigDict, Field


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class NavigateArgs(Strict):
    target_id: str  # per-scene enum injected: stations


class GraspArgs(Strict):
    object_id: str  # per-scene enum injected: objects


class PlaceArgs(Strict):
    object_id: str
    target_id: str  # per-scene enum injected: trays


class NavigateStep(Strict):
    step_id: str
    skill: Literal["navigate_to_point"]
    args: NavigateArgs


class GraspStep(Strict):
    step_id: str
    skill: Literal["grasp"]
    args: GraspArgs


class PlaceStep(Strict):
    step_id: str
    skill: Literal["place"]
    args: PlaceArgs


Step = Annotated[Union[NavigateStep, GraspStep, PlaceStep], Field(discriminator="skill")]


class Plan(Strict):
    decision: Literal["plan"]
    steps: list[Step] = Field(min_length=1, max_length=8)


class Rejection(Strict):
    decision: Literal["reject"]
    reason_code: Literal["UNKNOWN_ENTITY", "AMBIGUOUS", "OUT_OF_SCOPE", "INFEASIBLE"]
    explanation: str


class PlannerOutput(Strict):
    result: Annotated[Union[Plan, Rejection], Field(discriminator="decision")]
```

Task ID, scene ID and revision, observation sequence, timeouts and retry counts live in an orchestrator-owned envelope around `PlannerOutput`.

### 9.3 Provider-facing schema

Generate the JSON schema from the models above, then sanitise it per provider and keep the full checks local:

| Concern | What to do |
| --- | --- |
| Pydantic discriminated unions emit `oneOf` | Convert to `anyOf` and drop the `discriminator` keyword; Anthropic's structured outputs reject `oneOf`, and both OpenAI and Anthropic document `anyOf` support |
| Root must be an object (OpenAI) | Already satisfied by the `result` wrapper |
| All fields required, `additionalProperties: false` (OpenAI strict mode; Anthropic requires the latter too) | Satisfied by `extra="forbid"` and no defaults |
| Length and numeric constraints | Anthropic rejects array constraints beyond `minItems` 0 or 1, and numeric/string length limits: drop `maxItems` etc. from the provider schema and enforce them locally |
| Google Gemini | Accepts JSON Schema (including `anyOf`) on current models since its November 2025 update; still validate locally |
| Grounding | Inject `enum` lists of real station, tray and object IDs from the current scene registry |

Any provider can change its supported subset; keep the sanitiser small and covered by a test that sends the schema to the live API once per model change.

### 9.4 Operating rules

Prompts are files with hashes; the request, scene snapshot, raw response, validated plan, model ID, settings as sent, latency and token usage are logged for every call; at most one repair call and two planner calls per task; planning runs off the executor thread with a 20 s deadline; the explicit `reject` branch is the only way the model may decline. Use a small, cheap model during development and freeze the evaluation model before Phase 6.

---

## 10. Simulator control and fault injection

| Need | Preferred (`simulation_interfaces`) | Fallback (`ros_gz_interfaces` via bridge) |
| --- | --- | --- |
| Reset between episodes | `ResetSimulation` | `ControlWorld` (reset) |
| Set initial or disturbed object pose | `SetEntityState` | `SetEntityPose` |
| Spawn or remove a blocking obstacle | `SpawnEntity` / `DeleteEntity` | `SpawnEntity` / `DeleteEntity` |
| Pause in fault lock | `SetSimulationState` (paused) | `ControlWorld` (pause) |
| Query states | `GetEntitiesStates` (polling) | Pose topics bridged by `ros_gz_bridge` (streaming) |

In Gazebo these standard services appear under `/gzserver/…` when the server runs through `ros_gz_sim`'s `gzserver`; confirm the names with `ros2 service list` in Phase 0. Wrap them in a small `SimControl` adapter so the runner, the reset script and the fault injector never call Gazebo directly — that adapter is what makes a later port to another simulator feasible.

The **fault injector** is the only evaluation component that touches simulator state during an episode. It subscribes to execution events, applies faults through `SimControl` or private skill hooks, and logs to `injector.jsonl`. The executor neither imports nor subscribes to anything from it.

---

## 11. Evaluation and reporting tools

**Scenario manifest** (frozen with a hash before Phase 6):

```yaml
manifest_version: 1
scene_revision: transfer_world@v1
seed_policy: {development: [1, 99], evaluation: [101, 999]}
scenarios:
  - id: nom-t1-s101
    stratum: nominal
    template: t1
    request: "Put the red cube in the blue tray."
    seed: 101
    fault: null
  - id: fault-grasp-s203
    stratum: missed_first_grasp
    template: t2
    request: "Move the green block into the yellow tray."
    seed: 203
    fault:
      type: grasp_approach_offset
      trigger: grasp.approach_started
      attempt: 1
      params: {dx_m: 0.025}
```

**Metrics module.** Pure Python over `events.jsonl`, `terminal.json`, `injector.jsonl` and the manifest; unit-tested with synthetic episodes; outputs `summary.json`. Report every rate as a count, a percentage and a Wilson 95% interval:

```python
from math import sqrt


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)
```

**Dashboard.** A script renders `summary.json` and the episode records into static HTML (a templating engine plus a charting library such as Plotly or Vega-Lite): overview tiles with denominators, nominal/fault splits, coverage, a failure-taxonomy table, a filterable episode table, a per-episode timeline, and links to each MCAP for replay. Regenerating it from `runs/` is part of the release check.

**Report and video.** Markdown with Mermaid diagrams (export to PDF with Pandoc if you need a PDF); OBS Studio for screen capture, with the episode ID and commit visible on screen.

---

## 12. What not to adopt now — and why

| Tempting option | Why not yet | When it becomes reasonable |
| --- | --- | --- |
| An LLM agent framework (LangGraph, ROSA, RAI) running the executor | The executor must be deterministic and testable; the model is called at two points only (plan, optional diagnosis summary) | Wrap the *planner* in one later if you want to show framework fluency |
| ReAct-style tool calling that invokes motion skills directly | Bypasses validation, budgets and ownership — the opposite of the project's claim | Never for motion; fine for read-only tools |
| An MCP server exposing motion | Same reason | A read-only MCP server for logs and observations is a good stretch goal |
| A vector database service | A 10–20 section corpus does not need one | If the retrieval evaluation shows lexical misses |
| Containers for daily development on WSL with a GPU | Adds a graphics and device layer while you are still learning | CI already uses containers; add a dev container at Phase 7 for reproduction |
| Isaac Sim, camera perception, VLMs | Each adds a new uncertainty and hardware demands | After Phase 6, as the "next experiment" |
| A behaviour-tree rewrite of the executor | Not needed for a linear plan with flat recovery | When recovery becomes hierarchical, as a measured comparison |
| Gazebo Classic, ROS 1 tooling, `ROS_LOCALHOST_ONLY` | End of life or deprecated | — |

---

## Sources

Checked December 3, 2026. Mainstream judgements and recommendations are the author's; links establish facts about releases, support and capabilities.

- Releases and support: [ROS 2 Lyrical release](https://discourse.openrobotics.org/t/ros-2-lyrical-luth-released/55021) · [Gazebo ROS pairings](https://gazebosim.org/docs/latest/ros_installation/) · [Gazebo release support dates](https://gazebosim.org/docs/all/releases) · [MoveIt FAQ](https://moveit.ai/documentation/faqs/) · [Nav2 Lyrical release](https://discourse.openrobotics.org/t/nav2-lyrical-release-key-features/57666)
- Adoption: [2025 ROS Metrics Report](https://discourse.openrobotics.org/t/2025-ros-metrics-report/52575) · [Isaac Sim 6.2 ROS 2 installation](https://docs.isaacsim.omniverse.nvidia.com/6.2.0/installation/install_ros.html)
- Robots: [Clearpath manipulators (Jazzy)](https://docs.clearpathrobotics.com/docs/ros/config/yaml/manipulators) · [Clearpath manipulation in Gazebo](https://docs.clearpathrobotics.com/docs/ros/tutorials/manipulation/gazebo) · [Clearpath supported components](https://docs.clearpathrobotics.com/docs/ros/supported-components) · [Clearpath Nav2 demos](https://docs.clearpathrobotics.com/docs/ros/tutorials/navigation_demos/nav2/) · [UR Gazebo simulation](https://index.ros.org/r/ur_simulation_gz/) · [Robotiq packages move to robotiq-ros](https://discourse.openrobotics.org/t/robotiq-description-and-robotiq-controllers-releases-moving-from-ros2-robotiq-gripper-to-robotiq-ros/59562) · [Franka Gazebo bring-up](https://frankarobotics.github.io/docs/franka_ros2/franka_gazebo_bringup/doc/index.html) · [franka_ros2 releases](https://github.com/frankarobotics/franka_ros2/releases) · [TIAGo Harmonic port](https://index.ros.org/p/easynav_playground_tiago_worlds/) · [turtlebot3_manipulation changelog](https://docs.ros.org/en/jazzy/p/turtlebot3_manipulation/__CHANGELOG.html)
- Simulation and control: [gz_ros2_control demos](https://control.ros.org/lyrical/doc/gz_ros2_control/doc/index.html) · [Gazebo simulation interfaces](https://gazebosim.org/docs/all/ros2_sim_interfaces/) · [ros_gz_sim Jazzy changelog](https://docs.ros.org/en/jazzy/p/ros_gz_sim/__CHANGELOG.html) · [ros_gz_interfaces](https://docs.ros.org/en/jazzy/p/ros_gz_interfaces) · [Isaac Sim simulation control](https://docs.isaacsim.omniverse.nvidia.com/6.2.0/ros2_tutorials/bridge_configuration/tutorial_ros2_simulation_control.html)
- Navigation and manipulation: [Nav2 loopback simulator](https://docs.ros.org/en/jazzy/p/nav2_loopback_sim) · [Nav2 Route Server](https://index.ros.org/p/nav2_route/) · [Nav2 TwistStamped notice](https://discourse.openrobotics.org/t/notice-nav2-migrated-to-twiststamped-to-replace-twist-for-cmd-vel-topics/40944) · [Jazzy diff_drive_controller migration](https://control.ros.org/master/doc/ros2_controllers/doc/migration/Jazzy.html) · [twist_mux changelog](https://docs.ros.org/en/kilted/p/twist_mux/__CHANGELOG.html) · [moveit_py changelog](https://docs.ros.org/en/jazzy/p/moveit_py/__CHANGELOG.html) · [pymoveit2](https://pypi.org/project/pymoveit2/) · [MoveIt Servo](https://moveit.picknik.ai/main/doc/examples/realtime_servo/realtime_servo_tutorial.html)
- Environment: [WSL configuration](https://learn.microsoft.com/en-us/windows/wsl/wsl-config) · [WSLg GPU support for Gazebo](https://discourse.openrobotics.org/t/wslg-with-gpu-support-available-on-latest-version-of-gazebo-garden-and-harmonic/48128) · [ROS discovery range](https://docs.ros.org/en/jazzy/Tutorials/Advanced/Improved-Dynamic-Discovery.html) · [Using Python packages with ROS 2](https://docs.ros.org/en/lyrical/How-To-Guides/Using-Python-Packages.html) · [Workspace venv field report](https://discourse.openrobotics.org/t/uv-on-ros-2-a-field-report-on-workspace-level-virtual-environments-five-failure-modes-and-minimal-colcon-ament-proposals/57111)
- Logging and viewing: [MCAP as rosbag2 default](https://foxglove.dev/blog/mcap-as-the-ros2-default-bag-format) · [rosbag2 actions recording (Kilted)](https://docs.ros.org/en/kilted/p/rosbag2_test_common/__CHANGELOG.html) · [Foxglove pricing](https://www.foxglove.dev/pricing) · [Foxglove with ROS 2](https://docs.ros.org/en/lyrical/Related-Projects/Visualizing-ROS-2-Data-With-Foxglove.html) · [Lichtblick](https://lichtblick-suite.github.io/docs)
- CI: [action-ros-ci](https://github.com/ros-tooling/action-ros-ci) · [setup-ros](https://github.com/ros-tooling/setup-ros) · [ROS 2 CI discussion (action-ros-ci v0.4)](https://discourse.openrobotics.org/t/ros-2-windows-ci-on-github-actions-current-options-and-a-pixi-based-pattern/57736)
- Structured outputs: [OpenAI structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs) · [Azure OpenAI supported schema subset](https://learn.microsoft.com/azure/ai-foundry/openai/how-to/structured-outputs) · [Anthropic structured outputs](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) · [Gemini structured outputs update](https://blog.google/technology/developers/gemini-api-structured-outputs/)
- LLM–ROS landscape: [RAI (ROSCon 2024)](https://roscon.ros.org/2024/talks/Agent-based_AI_Framework_for_ROS_2.pdf) · [ROSClaw](https://arxiv.org/abs/2603.26997) · [ROS Discourse thread on robotics agents](https://discourse.openrobotics.org/t/building-and-integrating-ai-agents-for-robotics-experiences-tools-and-best-practices/52465)
