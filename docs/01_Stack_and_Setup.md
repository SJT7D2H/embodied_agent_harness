# Embodied Agent Harness — Stack and Setup

**Decision date:** December 2, 2026. **Purpose:** choose a practical development environment before implementing the learning plan.

Read next: [Learning Roadmap](02_Learning_Roadmap.md), then [Architecture and Evaluation](03_Architecture_and_Evaluation.md). These documents are a researched implementation plan; they do not claim that the software, benchmark, or video has already been produced.

## 1. Recommended starting point

Use **Windows 11 → WSL 2 → Ubuntu 26.04 → ROS 2 Lyrical → Gazebo Jetty**. Put the simulator, ROS nodes, and Python harness in the same Linux distribution. Use a remote LLM API initially. Choose a small mobile manipulation scene and a plain Python state machine.

Gazebo currently recommends Ubuntu 26.04, ROS 2 Lyrical, and Jetty for new users. Its documented previous-LTS alternative is Ubuntu 24.04, ROS 2 Jazzy, and Gazebo Harmonic. These are coherent version combinations; select them together. [S1]

There is no adoption census behind the word **mainstream** here. The defensible answer is the Ubuntu LTS + ROS 2 LTS + matching simulator ecosystem, with the current upstream recommendation above. Lyrical is supported through May 2031; Jazzy through May 2029. [S2]

**Compatibility rule:** prefer the current combination, but let a working robot/controller example decide the final selection in Phase 0. If the chosen model is supported only on Jazzy, use the complete 24.04/Jazzy/Harmonic combination. Do not make porting a vendor robot stack the first learning project. Freeze the selected combination before building the harness.

### The project stack

| Layer | Initial choice | Why it earns its place |
| --- | --- | --- |
| Host and editor | Windows 11; VS Code connected to WSL | Retain the existing desktop workflow while running robotics tools together in Linux. |
| Runtime | Ubuntu 26.04, ROS 2 Lyrical, Gazebo Jetty | Current official Gazebo/ROS pairing. [S1] |
| Simulation integration | `ros_gz`, `gz_ros2_control`, existing controller examples | Connect ROS state and commands to the simulated robot. [S3] |
| Harness | Python, `rclpy`, explicit state machine | Keep scheduling, deadlines, and recovery readable. |
| Planner | One model with structured-output support; local validation | Produce bounded symbolic plans through a provider adapter. |
| Retrieval | Small local Markdown corpus; keyword/lexical retrieval | Retrieve manual and fault evidence without operating another service. |
| Evidence | JSONL events, scenario files, metric script | Make every reported result traceable to an episode. |
| Dashboard | Small HTML/JavaScript view generated from recorded results | Show metrics, failure filters, and episode timelines. |

The last five rows are design recommendations, not claims that these particular tools dominate industry adoption. A logical monitoring/retrieval “sidecar” does not require a microservice platform.

## 2. Which of your computers?

**Start on the machine you can use consistently. The RTX 4060 laptop is a reasonable starting candidate for this deliberately small project; the 4090D is optional capacity.** This is an engineering estimate, not a benchmark of your machines. CPU, installed RAM, cooling, graphics compatibility, and scene complexity remain unknown.

| Consideration | RTX 4060 laptop | RTX 4090D desktop |
| --- | --- | --- |
| Initial work | One small scene, one episode at a time, remote planner | Same implementation; more room for optional workloads |
| Practical resource target | Prefer 32 GB system RAM and about 100 GB free SSD space | Prefer 32 GB RAM; 64 GB is useful for later expansion |
| If resources are constrained | Begin with existing RAM; reduce scene/rendering load and measure | Avoid increasing project scope merely because hardware is available |
| Best later use | Development and portable demonstrations | Longer batch runs, optional vision or local-model experiments |
| Final timing results | Run the primary benchmark entirely on one machine | Report a separate hardware stratum if also benchmarking here |

The RAM and storage figures are planning targets, not official minimums or a purchase recommendation. Verify actual RAM and GPU memory rather than inferring the whole configuration from the GPU name. Record power mode and whether the laptop is plugged in during timing runs.

Using an API planner separates language-model inference from simulator performance. If local inference later becomes a learning objective, measure memory use, latency, schema-validity rate, and task success on the chosen model. Do not promise a model size from VRAM alone.

## 3. Why Gazebo for this version?

The deciding requirement is **navigation + manipulation through ROS 2**, rather than the quality of a rendered demo.

| Simulator | Useful fit | Work still required | Decision |
| --- | --- | --- | --- |
| Gazebo | ROS integration, mobile-base examples, controller integration | Robot assembly, arm/gripper control, collision geometry, skill verification | Recommended for the literal three-skill project. [S3] |
| MuJoCo | Compact scripted manipulation experiments and direct simulation access | Controllers, skill wrappers, and a mobile base if literal navigation is required | Strong alternative for a manipulation-first scope. [S4] |
| Isaac Sim | Later perception and richer sensor experiments | Additional environment, asset, rendering, and compatibility work | Defer until the harness is complete. |

MuJoCo has a `ros-controls` integration: `mujoco_ros2_control`. Both Jazzy and Lyrical installation pages now document packages, so “MuJoCo has no ROS 2 integration” would be outdated. The Lyrical page's installation section and support matrix are not fully consistent; require an installation and launch check. Follow the bridge's MuJoCo dependency rather than independently upgrading the Python library underneath it. [S5]

Current MuJoCo documentation also describes the 4.0 packaging split between the main package, core simulation bindings, and viewer/rendering components. Pin the version that passes your tests instead of copying an old version number from a tutorial. [S4]

Isaac Sim's current requirements list an RTX 4080, 16 GB VRAM, and 32 GB RAM as the minimum configuration. The 4060 laptop should not be presented as meeting that listed GPU baseline. The 4090D is a more plausible candidate for a later trial, but this project does not need Isaac Sim. [S6]

### Choose an embodiment that matches the words

A fixed arm can **move its tool**, grasp, and place. It cannot navigate a mobile base. Keep these contracts distinct:

| Skill | Physical meaning |
| --- | --- |
| `navigate_to_point` | Move the robot's base to a named world location, then stop. |
| `grasp` | Acquire and retain a named object using the gripper. |
| `place` | Release the held object into a named target region and verify settling. |

Use a fixed arm as an intermediate exercise, with an internal helper named `move_tcp_to_pose`. For the final benchmark, use a **simple wheeled base carrying an arm and parallel gripper**. Begin with known stations and conservative waypoint paths; autonomous mapping and general navigation are later extensions.

A Panda/FR3-style arm on a small differential-drive base is a reasonable project model, but it is **not a verified turnkey Lyrical package**. The official `gz_ros2_control` examples provide separate mobile-base and gripper starting points. Integrating the chosen components remains project work. Franka's official simulation index currently links its FR3 Gazebo instructions to Jazzy, which is a concrete reason to consider the previous-LTS combination when using that reference. [S3] [S7]

In Phase 0, independently command compatible base, arm, and gripper examples; model meshes alone do not pass this compatibility check. Assemble the robot and prove cube retention and transport in Phase 1. If that integration consumes the phase budget, simplify to a short Cartesian arm and parallel gripper while preserving actual base motion and contact-based grasping. State that abstraction in the report.

## 4. Windows setup sequence

WSL 2 is the proposed Windows-hosted development route, not a certification of the entire robotics stack. Native Ubuntu is the fallback if persistent graphics or device/network issues block progress. Native Windows is technically possible: ROS 2 Lyrical lists Windows 11 as Tier 1, while Gazebo Jetty still labels its Windows support experimental. This difference motivates the Linux route. [S8] [S9]

### Step A — Install and verify WSL

In an administrator PowerShell window, follow Microsoft's installation guide. List available distributions before choosing one; distribution identifiers can change. For an existing WSL installation, update it first. [S10]

```powershell
wsl --update
wsl --list --online
wsl --install -d <exact-Ubuntu-26.04-name-from-the-list>
wsl --list --verbose
```

The angle-bracket value is a placeholder, not a command to paste unchanged. On a machine without WSL, Microsoft's `wsl --install` enables it and may require a restart. Confirm that the selected distribution uses WSL version 2 and that `/etc/os-release` reports the intended Ubuntu release. If 26.04 is unavailable through your installation route, follow Microsoft's supported import instructions or choose the complete previous-LTS stack. [S10]

Install the appropriate **Windows NVIDIA driver**. NVIDIA explicitly says not to install a Linux NVIDIA display driver inside WSL. A CUDA Toolkit is not a prerequisite for this API-planned Gazebo project. [S11]

### Step B — Establish one Linux workspace

Use a path such as `~/projects/embodied-harness`, with VS Code connected to that WSL distribution. Keep source, build outputs, and active logs in the Linux filesystem; Microsoft recommends matching the filesystem to the tools for performance. [S12]

Install ROS using the [official Lyrical Ubuntu deb instructions](https://docs.ros.org/en/lyrical/Installation/Ubuntu-Install-Debs.html), including repository setup, prerequisites, and the desktop installation. Then install the matched simulator packages. These are documented upstream commands, not commands tested on your hardware: [S1] [S3]

```bash
source /opt/ros/lyrical/setup.bash
sudo apt update
sudo apt install ros-lyrical-ros-gz ros-lyrical-gz-ros2-control ros-lyrical-gz-ros2-control-demos
ros2 launch gz_ros2_control_demos cart_example_position.launch.py
```

With that scene running, command the cart from a second WSL terminal: [S3]

```bash
source /opt/ros/lyrical/setup.bash
ros2 run gz_ros2_control_demos example_position
```

For the Jazzy fallback, follow the Jazzy installation guide and use the matching `ros-jazzy-*` packages. Keep one ROS distribution active in each terminal.

Use the distribution's Python interpreter for ROS-facing code. If adding a virtual environment, preserve access to the installed ROS Python packages and verify `import rclpy` inside it before adding dependencies. Avoid introducing a second Python distribution during the first milestone.

### Step C — Pass the environment gate

Record evidence for each check:

- A ROS publisher and subscriber communicate.
- A sample action accepts a goal, reports feedback, finishes, and cancels.
- Gazebo opens the example scene and moves a commanded joint.
- The same simple scene can run without the GUI and reset ten times.
- A log file records each reset and its initial-state checks.
- Compatible base, arm, and gripper controller examples accept commands; the assembled transfer is a Phase 1 milestone.

WSLg supports Linux GUI applications and accelerated OpenGL, but test the simulator viewer explicitly. A working `nvidia-smi` does not establish that a graphics backend works. [S13]

Keep all ROS processes in one WSL distribution initially. If later crossing the Windows/WSL boundary or using another machine, revisit DDS discovery, middleware settings, and firewall rules. Microsoft's mirrored networking mode supports multicast on supported Windows versions; it does not make every ROS network configuration automatic. [S14]

## 5. Freeze only what matters

After the gate passes, record Ubuntu release, ROS distribution and package versions, Gazebo version, middleware implementation, Windows GPU driver, robot/scene revisions, Python dependencies, and launch configuration. Retain asset licenses and attribution.

Use that configuration for the learning milestones. Add a container or reproducible installation script after the system works if it helps another person reproduce it. The initial deliverable needs a repeatable setup, not a container platform.

**First working session:** verify the environment and one controller example. **First robotics milestone:** a scripted, verified object transfer. The LLM belongs after both.

## Sources

Sources checked December 2, 2026. Recommendations, resource targets, and project scope are the author's engineering judgments; linked sources establish upstream capabilities and support.

[S1]: https://gazebosim.org/docs/latest/ros_installation/ "Gazebo: installing with ROS and supported pairings"
[S2]: https://github.com/ros2/ros2_documentation/blob/rolling/source/Releases.rst "ROS 2 release lifecycle"
[S3]: https://control.ros.org/lyrical/doc/gz_ros2_control/doc/index.html "ros-controls: Gazebo integration and component demos"
[S4]: https://mujoco.readthedocs.io/en/stable/python.html "MuJoCo Python bindings and packaging"
[S5]: https://control.ros.org/lyrical/doc/mujoco_ros2_control/doc/index.html "ros-controls: MuJoCo integration"
[S6]: https://docs.isaacsim.omniverse.nvidia.com/latest/installation/requirements.html "NVIDIA Isaac Sim requirements"
[S7]: https://franka.de/models-and-simulation "Franka official models and simulation index"
[S8]: https://github.com/ros2/ros2_documentation/blob/rolling/source/Releases/lyrical/supported-platforms.rst "ROS 2 Lyrical supported platforms"
[S9]: https://gazebosim.org/docs/jetty/install_windows/ "Gazebo Jetty Windows support"
[S10]: https://learn.microsoft.com/en-us/windows/wsl/install "Microsoft WSL installation"
[S11]: https://docs.nvidia.com/cuda/wsl-user-guide/index.html "NVIDIA CUDA on WSL guide"
[S12]: https://learn.microsoft.com/en-us/windows/wsl/setup/environment "Microsoft WSL development environment"
[S13]: https://learn.microsoft.com/en-us/windows/wsl/tutorials/gui-apps "Microsoft WSL GUI applications"
[S14]: https://learn.microsoft.com/en-us/windows/wsl/networking "Microsoft WSL networking"
