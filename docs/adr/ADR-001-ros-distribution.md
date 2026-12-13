# ADR-001: ROS distribution and simulator pairing

- Date: 2026-12-14 · Status: **accepted**
- Phase: 0 (step 0.3)
- Supersedes: the "Ubuntu 26.04 + ROS 2 Lyrical + Gazebo Jetty" proposal in `docs/01_Stack_and_Setup.md`

## Context

The plan documents disagree on the stack: `01_Stack_and_Setup.md` recommends the then-current
upstream pairing (Ubuntu 26.04 · ROS 2 Lyrical · Gazebo Jetty) and explicitly allows the previous
LTS pairing if a robot package is only released for it; `04_Toolchain_and_Workflow.md` §3 proposes
Ubuntu 24.04 · ROS 2 Jazzy · Gazebo Harmonic. The project owner has since fixed the constraint:
**only ROS 2 Jazzy and Gazebo Harmonic** (`gz`, `ros_gz`) may be used — no Gazebo Classic
(`gazebo_ros`), no `ign` commands, no ROS 1, no `moveit_commander`.

Host facts that constrain the choice: one Windows 11 desktop (Ryzen 9 7900X, 64 GiB, RTX 4090 D,
WSL 2.7.12) and an existing **Ubuntu 24.04.4** WSL distribution. Ubuntu 26.04 is not installed.

## Options considered

| Option | Support window | Evidence available on this machine | Cost to adopt |
| --- | --- | --- | --- |
| **Jazzy + Harmonic on Ubuntu 24.04** | Jazzy to May 2029, Harmonic to May 2029 | ROS apt repo offers `ros-jazzy-desktop 0.11.0`, `ros-jazzy-ros-gz`, `ros-jazzy-gz-ros2-control`, `ros-jazzy-navigation2 1.3.14`, `ros-jazzy-moveit`, `ros-jazzy-moveit-py 2.12.4`, `ros-jazzy-ur-simulation-gz 2.6.0`, `ros-jazzy-clearpath-simulator 2.9.6`, `ros-jazzy-robotiq-description`, `ros-jazzy-simulation-interfaces 1.5.1` | zero distribution work: Ubuntu 24.04.4 already present and WSLg works |
| Lyrical + Jetty on Ubuntu 26.04 | Lyrical to May 2031, Jetty to May 2031 | would require a new WSL distribution and re-validating every vendor package | a new distro plus unknown vendor gaps; `ur_simulation_gz` and Clearpath Jazzy paths are the documented ones |

Selection rule from `04` §3: "Both are mainstream; mixing them is not." The project owner's fixed
constraint removes the Lyrical option regardless of its longer support window.

## Decision

**Ubuntu 24.04.4 LTS · ROS 2 Jazzy · Gazebo Harmonic**, WSL 2 with WSLg for the GUI.
`ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` replaces the deprecated `ROS_LOCALHOST_ONLY`.
Simulator control goes through `simulation_interfaces` (preferred) with `ros_gz_interfaces` as the
documented fallback (`04` §10).

The harness code stays distribution-agnostic (Python + custom interfaces), so a later port to
Lyrical is a contained task rather than a rewrite.

## Evidence

- `docs/env/install.md` — the exact apt commands, resolved package versions and the apt-cache
  policy table that was used to confirm every package name before installing.
- `docs/gates/phase-0.md` — smoke tests a–f, which are what proves the pairing actually runs
  (GUI, headless sensors, ros2_control, Nav2, MoveIt).
- Gazebo version as installed: recorded in `docs/env/install.md`, read back with `gz sim --version`.

## Consequences

- **Easier:** every vendor path documented for this project (Clearpath Jazzy simulator, UR
  `ur_simulation_gz`, Robotiq description/controllers, Nav2 1.3.x, MoveIt 2.12.x) is available as
  a binary apt package; no source builds are needed for the stack itself.
- **Harder / disclosed:** Jazzy's `diff_drive_controller` requires **`TwistStamped`** velocity
  commands, so every node on the `cmd_vel` path must be stamped (`twist_mux` with its stamped
  option, Nav2 with `enable_stamped_cmd_vel: true`). rosbag2 on Jazzy does not record actions
  directly: bags need `--include-hidden-topics` plus explicit goal/result logging.
- Anchor points for later phases are one generation older than upstream's newest recommendation;
  the report must state the pairing and the reason.
