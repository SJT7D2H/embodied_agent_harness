# Environment install log — Phase 0

Everything below was executed on this machine on 2026-12-14. Version strings are copied verbatim.
Host inventory: `docs/env/host.md`. Pitfalls met on the way: `docs/phase-0/pitfalls.md`.

## 0. How commands are executed

Windows is the interactive side, WSL 2 (`Ubuntu-24.04`) is where ROS runs, and the project lives in
the Linux filesystem (`/home/sjt/embodied_agent_harness`), never on `/mnt/c`.

Rule learned in PF-0-03: **never inline shell code into a PowerShell string.** Every ad-hoc step is a
script file executed as

```powershell
wsl -d Ubuntu-24.04 -u sjt -- bash -lc "bash /home/sjt/embodied_agent_harness/.tmp/<script>.sh"
```

Long jobs (apt, colcon) run as one foreground `wsl` call inside a tracked background PowerShell task,
because a detached `nohup`/`systemd-run` job dies with its `wsl.exe` session (PF-0-02).

## 1. Base packages

```bash
apt-get update
apt-get install -y curl gnupg lsb-release software-properties-common mesa-utils \
  build-essential cmake git python3-venv python3-pip scrot imagemagick ffmpeg
```

`mesa-utils` provides `glxinfo` used by the graphics check; `scrot`/`imagemagick` capture screenshot
evidence; `ffmpeg` (7:6.1.1-3ubuntu5) assembles the evidence clip from window grabs (PF-0-16).

## 2. ROS 2 Jazzy apt source

```bash
# official ros2-apt-source deb, which installs /etc/apt/sources.list.d/ros2.sources
curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
apt-get install -y ros2-apt-source_*.deb     # from the ROS 2 Jazzy deb instructions
```

Resulting source (verbatim from `/usr/share/ros-apt-source/ros2.sources`):

```
Types: deb
URIs: https://packages.ros.org/ros2/ubuntu
Suites: noble
Components: main
```

## 3. Package set (each name was checked with `apt-cache policy` before installing)

| Package | Installed version |
| --- | --- |
| `ros-jazzy-desktop` | `0.11.0-1noble.20261105` |
| `ros-jazzy-ros-gz` | `1.0.25` |
| `ros-jazzy-gz-ros2-control` | `1.2.20` |
| `ros-jazzy-gz-ros2-control-demos` | vendored demos |
| `ros-jazzy-navigation2` | `1.3.14` |
| `ros-jazzy-nav2-bringup`, `ros-jazzy-nav2-loopback-sim`, `ros-jazzy-nav2-simple-commander` | same release train |
| `ros-jazzy-moveit` | `2.12.4` (includes `moveit_py`) |
| `ros-jazzy-ur-simulation-gz` | `2.6.0` |
| `ros-jazzy-ur-moveit-config` | `3.10.0` |
| `ros-jazzy-simulation-interfaces` | `1.5.1` |
| `twist-mux` | `4.5.0` |
| `ros-jazzy-teleop-twist-keyboard`, `ros-jazzy-foxglove-bridge` | vendored |
| `python3-colcon-common-extensions`, `rosdep`, `vcstool` | distro packages |
| `ros-jazzy-action-tutorials-cpp`, `-py`, `-interfaces` | smoke b |
| `ros-jazzy-rmw-cyclonedds-cpp` | `2.2.4-1noble.20261105.063358` — installed **after** the DDS discovery failure, see PF-0-04 |

Totals from the install log (`.tmp/install-ros2.log`):

```
INSTALL_WALL_S=870
ros-jazzy packages installed: 472
```

Download size ≈ 3.5 GB in `/var/cache/apt/archives`.

## 4. Gazebo: vendored build, no OSRF packages

`apt-cache policy gz-sim8 gz-harmonic libgz-sim8` → all `Candidate: none`. On Jazzy, `ros_gz` ships
*its own* Gazebo through `ros-jazzy-gz-sim-vendor` and `ros-jazzy-gz-tools-vendor`, so:

- the binary is `/opt/ros/jazzy/opt/gz_tools_vendor/bin/gz`, visible only after
  `source /opt/ros/jazzy/setup.bash` (PF-0-05);
- `gz sim --version` → `Gazebo Sim, version 8.15.0`.

## 5. Environment variables (in `~/.profile` **and** `~/.bashrc`)

```bash
export GALLIUM_DRIVER=d3d12
export MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
```

Why each one exists:

- `GALLIUM_DRIVER`/`MESA_D3D12_DEFAULT_ADAPTER_NAME`: without them WSLg reports
  `llvmpipe (LLVM 20.1.2, 256 bits)`; with them `glxinfo -B` reports
  `D3D12 (NVIDIA GeForce RTX 4090 D)` and `Accelerated: yes` (PF-0-01).
- Both files, not just `.bashrc`: automation runs `bash -lc`, which returns from `.bashrc`
  immediately (PF-0-08).
- `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp`: Fast DDS discovery never works in this WSL instance
  (PF-0-04). Verified by `SMOKE_A=PASS echo_lines=8 listener_lines=5 wall_s=11`.
- `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`: keeps the graph on this machine
  (`ROS_LOCALHOST_ONLY` is deprecated and ignored); CycloneDDS honours it.

The managed block is written by the idempotent script `.tmp/set-env.sh`, which appends or replaces
one `# >>> embodied_agent_harness env >>>` block in each file.

## 6. Verification commands

```bash
bash scripts/check_env.sh            # OS, resources, WSL, GPU, ROS, Gazebo, renderer, RMW
glxinfo -B | grep -E 'renderer|Accelerated'
gz sim --version
bash scripts/smoke_a_talker.sh
```

Snapshot of the accepted values (see `docs/gates/phase-0.md` for the dated evidence):

```
OpenGL renderer string: D3D12 (NVIDIA GeForce RTX 4090 D)
Accelerated: yes
Gazebo Sim, version 8.15.0
ROS_VERSION=2 ROS_DISTRO=jazzy
```

## 7. Things deliberately **not** installed

`gz-harmonic`, `gz-sim8`, ROS 1, Gazebo Classic (`gazebo_ros`), `moveit_commander`, and any
`kinova`/`clearpath` robot package that `apt-cache policy` reports as `none`
(`ros-jazzy-kinova-gen3`, `ros-jazzy-gen3-lite`, `ros-jazzy-clearpath-robot` all have no candidate).
