# Phase 0 — exit-gate evidence

Recorded 2026-12-14 on DESKTOP-R3V04NQ (Windows 11 25H2 · WSL 2.7.12.0 · Ubuntu 24.04.4 LTS).
Stack: ROS 2 Jazzy, Gazebo Sim 8.15.0 (vendored via `ros_gz`), CycloneDDS. Commit of the evidence
state: **7b7ab28** (`b6f3a8c` is the scaffolding commit before the smoke results landed).

Machine-readable context: `docs/env/host.md`, `docs/env/install.md`, `docs/env/manifest.md`.

## 0.4 — Six smoke tests

| # | Smoke test | Verdict | Wall | Key number | Log |
| --- | --- | --- | --- | --- | --- |
| a | Talker / listener (topics + discovery) | **PASS** | 11 s | `echo_lines=8 listener_lines=5`, `ros2 node list` → `/talker` | `a_smoke.log` |
| b | Fibonacci action: goal, feedback, result, **cancel** | **PASS** | 9 s | `goals_canceling=1`, `status=5` (CANCELED), `sequence=[0,1,1,2,3]` | `b_smoke.log` |
| c1 | `gz sim` GUI on the reset world | **PASS** | — | window `1000x845`, renderer `D3D12 (NVIDIA GeForce RTX 4090 D)`, screenshot | `c_gui.log`, `c_gui.png` |
| c2 | GPU lidar, server-only, `--headless-rendering` | **PASS** | — | `/lidar/points` frame `stamp sec:3 nsec:284000000`, `width: 640`, `point_step: 32`; teardown exits 139 (PF-0-06) | `c_headless.log` |
| d1 | `gz_ros2_control` diff-drive demo, `TwistStamped` → odom | **PASS** | 16 s | travelled `0.612 m` vs `0.600 m` predicted (+2 %) | `d_smoke.log` |
| d2 | `gz_ros2_control` cart demo, `FollowJointTrajectory` | **PASS** | 15 s | `slider_to_cart` `1.0000 → 1.2000` (Δ 0.2000) | `d_smoke.log` |
| e | Nav2 loopback demo (no Gazebo) | **PASS** | 15 s | `NavigateToPose` `status=4`, 284 feedback messages, goal done in 2.9 s | `e_smoke.log` |
| f | UR5e + MoveIt + Gazebo, plan and execute | **PASS** | 12 s | `error_code.val=1`, `planned_trajectory_points=16`, `move_action` up after 0.0 s, controllers active at 7 s | `f_smoke.log` |

Notes that belong with those numbers:

- **a** only passes with CycloneDDS. Fast DDS discovery is dead in this WSL instance (PF-0-04).
- **b** needs the **C++** tutorial server; the Python one silently ignores cancellation (PF-0-09).
- **c** GUI and headless were the first runs, before the timing wrapper existed, so their wall time is
  not in the logs; the pass criteria are the renderer string, the window geometry, the screenshot and
  the lidar frame contents.
- **e** runs the **tb4** loopback variant and needs a manual `/initialpose`; the shipped tb3 variant
  never recovers its `map` frame (PF-0-11).
- **f** prints `Semantic description is not specified for the same robot as the URDF` and starts
  RViz even with `launch_rviz:=false`; neither affects the motion result.

## 0.8 — Reset check

`scripts/reset_check.sh` → `docs/gates/phase-0/reset_check.log`:

```
RESET_CHECK=PASS verified=10/10
```

Ten consecutive resets through `ros_gz_interfaces/srv/ControlWorld`
(`/world/phase0_reset_world/control`), each verified against `config/scene_registry.yaml` for 7
entities (3 cubes, 2 tables, 2 trays) at 5 mm / 0.01 rad: `worst_dpos=0.0mm`, `worst_dyaw=0.0000rad`
on every attempt. Two contract-vs-world defects were found and fixed on the way (PF-0-14, PF-0-15).

## 0.5 — Robot spike (ADR-002)

| Item | Verdict | Number | Wall |
| --- | --- | --- | --- |
| 1 base: 1 m + 90° | **PASS** | `dx=1.010 m` (err +10 mm), `dyaw=+1.581 rad` (err +11 mrad) | 14 s |
| 2 arm: two named poses | **PASS** | pose A err 0.0083 rad, pose B err 0.0099 rad, both `error_code=1` | 11 s + retry |
| 3 gripper: open/close | **PASS** | action interface `FollowJointTrajectory`; `right 0.0048↔0.0000`, `left 0.0048↔0.0000`, all 4 goals `error_code=0` | 25 s + 12 s |
| 4 grasp: 5 trials | **PASS 5/5** | lift `0.0511–0.0512 m`, hold 10 s, slip `0.0000 m`; 45 mm / 80 g cube, friction `mu=1.0` | ~75 s |
| 5 RTF, 2 min headless | **partially met** | base scene: `rtf=1.03`, `sim_s=123.5 / wall_s=120.0` (headless `gz_ros2_control` cart scene). Arm scene: **no number** — headless segfaults in `GazeboSimSystem::write` before the first `/clock` sample (PF-0-24), and the GUI retry aborts in `QSGRenderLoop::handleContextCreationFailure` (PF-0-28), so item 5 is measured for the base only | 120 s + 120 s |

Candidate A is blocked: `ros-jazzy-kinova-gen3`, `ros-jazzy-gen3-lite`, `ros-jazzy-clearpath-robot`
have no candidate in this apt index (`ros-jazzy-clearpath-simulator` 2.9.6 exists, the arm does not).

## 0.6 — Repository, lint, tests

| Check | Result |
| --- | --- |
| `colcon build --packages-select harness_core` | `Summary: 1 package finished [1.76s]`, `BUILD_RC=0` |
| `colcon test --packages-select harness_core` | `Summary: 11 tests, 0 errors, 0 failures, 0 skipped` |
| `pytest src/harness_core/test -q` | `11 passed in 0.02s` |
| `pre-commit run --all-files` | ruff + ruff-format **Passed**; **mypy Passed** after the hook pattern was fixed to `^src/harness_core/harness_core/.*\.py$` (PF-0-18) |
| GitHub Actions | **met** — run `49209951473` on `adb654f`: `lint` 29 s and `build-test` 3m12s, both `success`; the first run on `4ee517a` failed on `Invalid email "sjt@localhost"` (PF-0-26). Repository: <https://github.com/SJT7D2H/embodied_agent_harness> |

## 0.1 / 0.2 — Host and WSL

- `docs/env/host.md`: Ryzen 9 7900X, 64 GiB DDR5-5600, RTX 4090 D 24 564 MiB, Windows 11 Pro 25H2
  `10.0.26200.9974`, driver `32.0.16.1088`, power plan "Balanced".
- Renderer after the fix: `D3D12 (NVIDIA GeForce RTX 4090 D)`, `Accelerated: yes`.
- `.wslconfig` already carried `memory=48GB`, `swap=32GB`, `vmIdleTimeout=-1`,
  `networkingMode=mirrored`; it was **not modified**.

## 0.7 — Contract

`docs/contract.md` + `config/scene_registry.yaml` (v0). The reset check consumed the registry and
therefore exercised it; three cube `z` values were corrected from the estimate to the contact height
(PF-0-14).

## Evidence clip

`docs/gates/phase-0/phase0_clip_7b7ab28.mp4` — 43.07 s, 1000×844, 646 frames, overlay
`embodied_agent_harness  Phase 0  commit 7b7ab28`; content: the `gz_ros2_control` diff-drive demo
driving squares in the Gazebo GUI (frame grab of the window itself, because `x11grab` of `:0` is
black under WSLg). Still frame: `clip_frame.png`.

## Gate verdict

| Exit-gate line | Status |
| --- | --- |
| All six smoke tests pass | **met** (a–f, with the caveats above) |
| Chosen robot passes items 1–3 and 5; item 4 recorded | **partially met** — items 1–3 pass; item 4 recorded 5/5 on the isolated gripper rig; item 5 passes on the base scene only (`rtf=1.03`). The arm scene yields no RTF: two independent crashes (PF-0-24, PF-0-28). Under the roadmap candidate-B fallback the base and arm are validated separately and the integration is Phase 1A's first task, so this line cannot be closed here |
| 10/10 verified resets | **met** |
| CI green; ADR-001/002 merged; ADR-003 drafted | **met** — ADR-001/002 accepted, ADR-003 `proposed` (owner sign-off pending); CI green on `adb654f` (run `49209951473`); public repository published with a repo-scoped deploy key (ADR-010) |
| Environment manifest v0 | **met** — `docs/env/manifest.md` (854 package lines, `ros2 doctor --report` included) |

### 02 §0.4 definition of done, checked at the end of Phase 0

| Item | Status |
| --- | --- |
| Merged to `main` through a pull request; CI green | **not met for 0.1–0.8** — those commits were pushed straight to `main`; the PR lane starts with #1 (this document change). Recorded rather than back-dated |
| Unit tests for new pure-Python logic; scripted check for new ROS behaviour | **met** — 11 pytest cases; every ROS claim above has a script and a log in `docs/gates/phase-0/` |
| Gate evidence with raw counts | **met** — tables above quote counts, metres, radians and seconds |
| ADRs for the phase's decisions | **met** — 001, 002, 003 (`proposed`), 010 |
| 30–60 s clip labelled with the commit hash | **met** — 43.07 s, overlay `commit 7b7ab28` (the commit the clip was recorded at) |
| Environment manifest updated if a package changed | **met** — no package was added after `manifest.md` v0; `package.xml` changed only its maintainer address |
| Risk register (02 §9.1) reviewed | **met** — see `docs/phase-0/risk-review.md` |

Open items carried into Phase 1A: mount the Robotiq 2F-85 on the UR5e with one URDF / MoveIt / control
set and repeat the grasp trials on the assembled robot; measure the arm-scene RTF once that scene
starts at all (PF-0-24, PF-0-28); review the 28 pitfalls and accept or rewrite ADR-003's Rung 1
decision. The isolated rig is `simulation/gripper_rig/`, its controllers are in
`config/gripper_rig_controllers.yaml`, and the evidence is
`docs/gates/phase-0/spike_gripper.json`.
