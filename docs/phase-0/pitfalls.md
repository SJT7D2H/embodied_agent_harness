# Phase 0 — pitfalls

Format: `templates/pitfall.md`. Everything here was found **by the agent** during Phase 0 and stays
`status: unreviewed` until the project owner accepts the entry.

---

### PF-0-01 · WSLg reports `llvmpipe` (software rendering) even though `/dev/dxg` and `d3d12_dri.so` exist
- found_by: agent · step: 0.2 · date: 2026-12-14 · status: unreviewed
- cost: ~10 min · seen: 1 · severity: high · transferable: yes
- symptom: `glxinfo -B` →
  `OpenGL renderer string: llvmpipe (LLVM 20.1.2, 256 bits)` and `Accelerated: no`,
  while `ls /dev/dxg` → `crw-rw-rw- 1 root root 10, 258` and
  `/usr/lib/x86_64-linux-gnu/dri/d3d12_dri.so` is present. Mesa 25.2.8, WSLg 1.0.73.2.
- cause: two separate things. (1) Ubuntu's Mesa loader does not auto-select the `d3d12` gallium
  driver in this WSLg setup, so it falls through to `swrast`. (2) Once forced to `d3d12`, Mesa picks
  the **first** D3D12 adapter, which on this machine is the AMD iGPU
  (`D3D12 (AMD Radeon(TM) Graphics)`), not the RTX 4090 D.
- fix: put `export GALLIUM_DRIVER=d3d12` and `export MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA` in
  `~/.bashrc` (block appended 2026-12-14, `docs/env/install.md`). After the fix:
  `OpenGL renderer string: D3D12 (NVIDIA GeForce RTX 4090 D)`, `Accelerated: yes`.
- earlier signal: `Accelerated: no` on the very first `glxinfo -B`; the roadmap's done-when line says
  exactly this ("reports the D3D12/NVIDIA renderer rather than `llvmpipe`").
- prevention: the GUI smoke test (0.4c) re-reads the renderer and the gate file records the exact
  string; any return of `llvmpipe` is a gate failure, not a warning.
- tags: wsl, wslg, mesa, d3d12, graphics

---

### PF-0-02 · Long installs die when the `wsl.exe` session that started them exits
- found_by: agent · step: 0.3 · date: 2026-12-14 · status: unreviewed
- cost: ~10 min · seen: 2 · severity: medium · transferable: yes
- symptom: `apt-get install` started with `nohup ... &` inside
  `wsl -d Ubuntu-24.04 -u root -- bash -lc "..."` stops mid-download the moment the PowerShell call
  returns (log ends at `Get:137`, `ps aux | grep apt` finds nothing). The same thing happens when the
  job is started as a transient unit:
  `systemd-run --unit=rosinstall --collect /bin/bash -c 'bash .../install-ros.sh >> .../install-ros.log'`
  → `journalctl -u rosinstall` shows
  `Dec 14 00:54:24 ... Stopping rosinstall.service ... Deactivated successfully.`
  27 s after it started, while the WSL VM itself keeps running (`uptime -s` unchanged).
- cause: WSL tears down processes belonging to a `wsl.exe` session when that session's client exits;
  neither `nohup` nor a systemd transient unit created from that session survives it. The VM stays
  alive (`vmIdleTimeout=-1`), but the process tree does not.
- fix: run long jobs in the **foreground of one long-lived session** and poll them from other, short
  sessions: start `wsl ... -- bash -lc "bash install-ros.sh > log 2>&1"` as a background *PowerShell
  task* (the task keeps the session open) and read the log file from separate calls. apt resumes from
  `/var/cache/apt/archives`, so a killed run costs only the partially downloaded file.
- earlier signal: the first nohup run stopped at exactly the same `Get:` count as the session
  teardown; comparing `uptime -s`, `boot_id` and `journalctl -u <unit>` told VM-life from
  process-life apart.
- prevention: `docs/env/install.md` documents the pattern; long-running steps are always launched as
  tracked background PowerShell tasks, never as detached jobs inside a short session.
- tags: wsl, systemd, apt, process-supervision

---

### PF-0-03 · `$()` and nested quotes in a PowerShell string are expanded by PowerShell, not by bash
- found_by: agent · step: 0.1–0.3 · date: 2026-12-14 · status: unreviewed
- cost: ~5 min · seen: 3 · severity: low · transferable: yes
- symptom: three distinct failures from the same habit of inlining shell code into
  `wsl ... -- bash -lc "..."`:
  `Exception calling "Create" with "1" argument(s): "At line:1 char:248 ... The string is missing the terminator: \"."`,
  `apt-cache: The term 'apt-cache' is not recognized as a name of a cmdlet, function, script file, or executable program.`
  (PowerShell had already evaluated the `$(apt-cache policy ...)` subexpression), and
  `bash: -c: line 1: unexpected EOF while looking for matching `''`.
- cause: PowerShell parses double-quoted strings first: `$(...)` becomes a PowerShell subexpression,
  `$(...)` inside a loop body is evaluated on the Windows side, and `\"` is not a bash escape inside a
  PowerShell string. Every layer decodes and re-encodes the text.
- fix: write the script to a file and execute the file: `bash /home/sjt/embodied_agent_harness/.tmp/x.sh`.
  Keep the PowerShell layer to literal paths only; no `$`, no backticks, no nested quotes.
- earlier signal: the very first failure already showed the line/char offset pointing into the
  PowerShell wrapper, not into bash.
- prevention: ad-hoc shell work goes into `.tmp/*.sh` (git-ignored); the scripts that matter are
  promoted into `scripts/` with a header comment.
- tags: powershell, wsl, tooling

---

### PF-0-04 · Fast DDS discovery is completely dead inside this WSL 2 instance; CycloneDDS works
- found_by: agent · step: 0.4a · date: 2026-12-14 · status: unreviewed
- cost: ~2.5 h · seen: 1 · severity: blocker · transferable: yes
- symptom: two ROS 2 Jazzy processes in the **same** WSL instance never see each other.
  `ros2 node list` prints nothing, `ros2 topic list` shows only `/parameter_events` `/rosout`, and
  `ros2 topic echo /chatter --once` →
  `WARNING: topic [/chatter] does not appear to be published yet` /
  `Could not determine the type for the passed topic`,
  while the peer keeps logging `[INFO] ... [talker]: Publishing: 'Hello World: 6'`.
  Isolated facts: both processes in the same netns (`readlink /proc/*/ns/net` → `net:[4026531833]`),
  `/dev/shm` 24 G free with `fastrtps_*` segments and `fastrtps_port7000` present, talker bound
  `0.0.0.0:7410/7411` per `ss -uanp`. IPv4 multicast itself is healthy: a plain Python
  `sendto(239.255.0.1:7599)` reached a receiver in a second process in 1.01 s (`MCAST_OK`).
  Not fixed by: `ROS_AUTOMATIC_DISCOVERY_RANGE` LOCALHOST/SUBNET (A/B with identical values on both
  sides), `FASTDDS_BUILTIN_TRANSPORTS=UDPv4`, `ROS_STATIC_PEERS=127.0.0.1`, `ROS_DOMAIN_ID=42`,
  `ros2 daemon stop`, `--no-daemon`, running the binary directly instead of `ros2 run`, 60 s polling.
- cause: Fast DDS (the Jazzy default RMW) fails to exchange SPDP under `networkingMode=mirrored` in
  `.wslconfig` (WSL shares the Windows network stack; `lo` has no multicast flag —
  `1: lo: <LOOPBACK,UP,LOWER_UP>`, `link/loopback`). Root cause not isolated further, see the fix.
- fix: `export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp` (package `ros-jazzy-rmw-cyclonedds-cpp`
  2.2.4-1noble.20261105.063358), persisted in `~/.profile` **and** `~/.bashrc`. With it, smoke a
  passed on the first attempt: `SMOKE_A=PASS echo_lines=8 listener_lines=5 wall_s=11`,
  `ros2 node list` → `/talker`, `ros2 topic echo /chatter --once` → `data: 'Hello World: 5'`,
  `demo_nodes_cpp listener` → `[INFO] ... [listener]: I heard: [Hello World: 6]`.
- earlier signal: the first empty `ros2 node list` while the talker was already publishing. One
  `apt install ros-jazzy-rmw-cyclonedds-cpp` would have skipped the entire matrix. Rule of thumb:
  when local IPC fails, **swap the middleware before auditing the network**.
- prevention: every script that needs DDS sources `/opt/ros/jazzy/setup.bash` and then sets
  `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp`; `scripts/check_env.sh` prints `RMW_IMPLEMENTATION` so a
  shell running without it is visible in the environment fingerprint.
- tags: ros2, dds, fastdds, cyclonedds, wsl, networking

---

### PF-0-05 · `gz` looks uninstalled unless `/opt/ros/jazzy/setup.bash` is sourced (vendor package)
- found_by: agent · step: 0.3 · date: 2026-12-14 · status: unreviewed
- cost: ~15 min · seen: 2 · severity: medium · transferable: yes
- symptom: `command -v gz` empty; `apt-cache policy gz-sim8 gz-harmonic libgz-sim8` all
  `Candidate: none`; first conclusion was "Gazebo Harmonic did not install".
- cause: on Jazzy, `ros_gz` uses **vendored** builds (`ros-jazzy-gz-sim-vendor`,
  `ros-jazzy-gz-tools-vendor`). There is no OSRF `gz-harmonic` apt package in this installation.
  The binary sits at `/opt/ros/jazzy/opt/gz_tools_vendor/bin/gz` and reaches `PATH` only after
  sourcing the ROS setup.
- fix: source `/opt/ros/jazzy/setup.bash` before any Gazebo check. `gz sim --version` →
  `Gazebo Sim, version 8.15.0`.
- earlier signal: `dpkg -l | grep -i gz` already listed the vendor packages beside the absent `gz-sim8`.
- prevention: `scripts/check_env.sh` sources the setup, then prints `gz sim --version` and
  `ros2 pkg prefix ros_gz_sim` together.
- tags: gazebo, ros_gz, packaging, path

---

### PF-0-06 · `gz sim` exits 139 (segmentation fault) when it is killed after a headless capture
- found_by: agent · step: 0.4c · date: 2026-12-14 · status: unreviewed
- cost: ~10 min · seen: 3 · severity: low · transferable: yes
- symptom: after a clean 2 s data capture, teardown prints `Segmentation fault (core dumped)` and
  the wrapper records `gz_exit_status=139`, although `/lidar/points` had already delivered frames
  (`stamp sec:3 nsec:284000000`, `width: 640`, `point_step: 32`, `row_step: 20480`).
- cause: Gazebo Sim 8.15.0 does not shut down cleanly when the server-only process is killed while
  its rendering thread is inside `--headless-rendering`.
- fix: treat exit code 139 as teardown noise; the verdict comes from the captured data. Where a clean
  exit matters, `kill -INT`, wait 5 s, then `kill -KILL`.
- earlier signal: the crash message always appears *after* the last data line.
- prevention: smoke scripts record the data evidence and the teardown exit code separately, and
  `docs/gates/phase-0.md` quotes them in two different columns.
- tags: gazebo, gz-sim, headless, shutdown

---

### PF-0-07 · Gazebo GUI starts paused, so a healthy-looking window produces no sensor data
- found_by: agent · step: 0.4c · date: 2026-12-14 · status: unreviewed
- cost: ~10 min · seen: 1 · severity: medium · transferable: yes
- symptom: `gz sim -v 3 phase0_reset_world.sdf` opens a window that looks fine
  — `xwininfo -root -tree` shows `1000x845+38+59` with the class `gz-sim-gui` — but the transport
  bar shows a Play button and `0.00 %`, and nothing ever moves.
- cause: the world defaults to paused in the GUI; the roadmap lists this for the Clearpath simulator.
- fix: press Play, start with `gz sim -r`, or unpause through the world control service
  `/world/<name>/control` with `gz.msgs.WorldControl` and `pause: false`.
- earlier signal: `0.00 %` in the bottom-left corner of the first screenshot.
- prevention: headless smoke runs always pass `-r`; the GUI evidence screenshot records the
  simulation percentage next to the renderer string.
- tags: gazebo, gui, paused, simulation-control

---

### PF-0-08 · `~/.bashrc` returns early for non-interactive shells, so its exports never reach `bash -lc`
- found_by: agent · step: 0.2 · date: 2026-12-14 · status: unreviewed
- cost: ~15 min · seen: 2 · severity: medium · transferable: yes
- symptom: after adding `GALLIUM_DRIVER=d3d12` to `~/.bashrc`, `wsl ... -- bash -lc 'glxinfo -B'`
  still printed `OpenGL renderer string: llvmpipe (LLVM 20.1.2, 256 bits)`, while an interactive
  shell showed the D3D12 renderer. Ubuntu's `~/.bashrc` opens with
  `case $- in *i*) ;; *) return;; esac`.
- cause: all automation calls use `bash -lc`, a non-interactive login shell: it reads `~/.profile`
  and then returns from `.bashrc` on the first line.
- fix: keep the exports in **both** `~/.profile` and `~/.bashrc` via one idempotent managed block
  (`.tmp/set-env.sh`). Verified with `bash -lc 'echo $GALLIUM_DRIVER'` → `d3d12`.
- earlier signal: the renderer string differed between an interactive shell and a script.
- prevention: `scripts/check_env.sh` reports the renderer *and* the variables from inside a
  `bash -lc`, i.e. from the same kind of shell automation uses.
- tags: bash, wsl, environment, automation

---

### PF-0-09 · The Python Fibonacci action server silently ignores cancellation
- found_by: agent · step: 0.4b · date: 2026-12-14 · status: unreviewed
- cost: ~10 min · seen: 1 · severity: low · transferable: yes
- symptom: with `ros2 run action_tutorials_py fibonacci_action_server`, a goal of order 20 was
  accepted and streamed feedback, the client called `cancel_goal_async()` at feedback #3, and:
  `cancel_response.goals_canceling = 0` then `status = 4` (SUCCEEDED) with the full 21-element
  sequence — the goal ran to completion.
- cause: the tutorial *Python* server does not implement a cancel callback that accepts the request;
  rclpy's default handler rejects it. The C++ tutorial server does accept and honours it.
- fix: run `action_tutorials_cpp fibonacci_action_server` instead. Same client then reports
  `cancel_response.goals_canceling = 1`, `status = 5` (CANCELED), `sequence = [0, 1, 1, 2, 3]`,
  `SMOKE_B=PASS wall_s=9`.
- earlier signal: the cancel response arrived suspiciously fast and carried an empty
  `goals_canceling` list — that alone already says "not accepted", before waiting for the result.
- prevention: smoke b asserts `goals_canceling >= 1` *and* `status == 5`, so a silent reject fails
  the check instead of passing on the goal's normal completion.
- tags: ros2, actions, cancel, rclpy, demo-nodes

---

### PF-0-10 · `pkill -f` matches the wrapper's own command line and kills the calling shell
- found_by: agent · step: 0.3–0.4 · date: 2026-12-14 · status: unreviewed
- cost: ~10 min · seen: 3 · severity: medium · transferable: yes
- symptom: `wsl ... bash -lc "bash smoke_x.sh"` returns **exit code 15** with no output, because the
  script's `pkill -f fibonacci_action_server` also matched the `bash -lc "… fibonacci_action_server …"`
  wrapper (and the PowerShell string that contains it). A second form:
  `pgrep: only one pattern can be provided` /
  `Try 'pgrep --help' for more information.` from `pgrep -f "[g]z sim" "[r]os_gz_sim"`.
- cause: `-f` matches the full command line, and the pattern appears in the caller's own command
  line; `pgrep`/`pkill` accept exactly one pattern, the rest are treated as flags.
- fix: bracket the first character so the pattern cannot match itself —
  `pkill -f "[f]ibonacci_action_server"`, `pkill -KILL -f "[g]z sim"` — and issue one call per
  pattern instead of stacking patterns.
- earlier signal: a script that produced *no* output at all but a non-zero exit; the missing output
  is the tell, because the shell died before its first line ran.
- prevention: all `scripts/smoke_*.sh` use bracketed patterns and one pattern per call.
- tags: bash, pkill, process-control, tooling

---

### PF-0-11 · The Nav2 loopback demo publishes no `map` frame until it receives `/initialpose`; the TB3 variant never recovers
- found_by: agent · step: 0.4e · date: 2026-12-14 · status: unreviewed
- cost: ~1.5 h · seen: 2 · severity: high · transferable: yes
- symptom: `ros2 launch nav2_bringup tb3_loopback_simulation.launch.py use_rviz:=false` starts
  everything, but every costmap repeats
  `Timed out waiting for transform from base_link to map to become available, tf error: Invalid frame ID "map" passed to canTransform argument target_frame - frame does not exist`,
  `bt_navigator` stays `inactive [2]`, and a `NavigateToPose` goal is accepted then aborted after
  72 s with `GridBased plugin failed to plan from (0.00, 0.00) to (1.00, 0.00)` /
  `Costmap timed out waiting for update`. A TF probe over `/tf` + `/tf_static` found exactly one
  edge, `odom -> base_footprint  stamp=0.000000000`.
- cause: two things. (1) `nav2_loopback_sim` publishes `map -> odom` only after it has been given an
  initial pose, so without `/initialpose` the tree has no `map` frame at all. Publishing
  `PoseWithCovarianceStamped` on `/initialpose` (`frame_id: map`, origin, `w: 1.0`) adds
  `map -> odom` and lets `bt_navigator` reach `active [3]`. (2) Even then, the shipped **tb3**
  variant's global costmap never receives the frame inside its component container
  (external `tf2_echo map base_link` succeeds at the same time), and the goal aborts.
- fix: use the tb4 variant and publish an initial pose first —
  `ros2 launch nav2_bringup tb4_loopback_simulation.launch.py use_rviz:=false`, then
  `ros2 topic pub --once /initialpose …`, then send the goal. Result:
  `SMOKE_E=PASS`, `status=4`, `SMOKE_E_ELAPSED_S=2.9`, `wall_s=15`.
- earlier signal: `ros2 lifecycle get /bt_navigator` → `inactive [2]` minutes after launch, plus the
  costmap's `Invalid frame ID "map"` — both say "TF tree is missing a frame", not "Nav2 is broken".
- prevention: `scripts/smoke_e_nav2.sh` always publishes the initial pose and asserts
  `grep -qE '^active'` on the lifecycle state (see PF-0-12 for why the anchor matters).
- tags: nav2, tf, loopback-sim, initialpose, gazebo-free

---

### PF-0-12 · Substring matching turned "wait for active" into "wait forever" in two smoke drivers
- found_by: agent · step: 0.4d–0.4e · date: 2026-12-14 · status: unreviewed
- cost: ~25 min · seen: 2 · severity: medium · transferable: yes
- symptom: `smoke_d` reported `-- controllers never became active within 90 s --` while the launch
  log two lines earlier said `Successfully switched controllers! … Configured and activated
  diff_drive_base_controller`; `smoke_e` broke out of its wait loop within 5 s and then sent the
  goal to a genuinely inactive `bt_navigator` (`SMOKE_E=FAIL reason=goal_rejected`).
- cause: `grep -q active` / `grep -c "…active"` also matches **`inactive`**. The loop exited early
  (smoke e) or the retry path never triggered when the string was read from a leftover file
  (smoke d, where a stale `gz sim` from smoke c was also still alive, `gz sim server` PID 499).
- fix: anchor the state match (`grep -qE '^active'`) and read the controller list through a file that
  is rewritten on every attempt (`ros2 control list_controllers >/tmp/ctl.out`); kill leftover
  simulators before each case. Both smoke drivers then passed on the next run
  (`SMOKE_D=PASS cases=2`, `SMOKE_E=PASS`).
- earlier signal: the wait loop finishing *too fast* for a 90 s budget, i.e. the elapsed time in the
  log contradicting the message.
- prevention: log the raw tool output next to every verdict, and never grep a status word that is a
  prefix of another status word.
- tags: bash, grep, lifecycle, tooling, methodology

---

### PF-0-13 · A single large joint-space jump aborts with `CONTROL_FAILED` (−4) on the UR5e demo
- found_by: agent · step: 0.5 item 2 · date: 2026-12-14 · status: unreviewed
- cost: ~20 min · seen: 2 · severity: medium · transferable: yes
- symptom: MoveIt goal to pan 0.0 / lift −1.2 / elbow 0.8 / wrist_1 −1.0 / wrist_2 0 / wrist_3 0
  returned `error_code=-4` (CONTROL_FAILED) with `worst_joint_error=0.8000 rad` — the elbow never
  moved — while the next, smaller pose succeeded (`error_code=1`, 0.0090 rad). Reducing
  `max_velocity_scaling_factor` from 0.3 to 0.2 did not change it.
- cause: from the spawn/home pose (`shoulder_lift=-1.570 wrist_1=-1.570`) the planned trajectory asks
  for a step the `scaled_joint_trajectory_controller` refuses to follow within its limits; the
  controller aborts the whole trajectory instead of clipping it.
- fix: send an intermediate target first (pose A became pan 0.30 / lift −0.50 / elbow 0.30 /
  wrist_1 −0.50 → `error_code=1`, 0.0083 rad), then the far pose. Both then pass:
  `SPIKE_ITEM2=PASS (A=True B=True)`.
- earlier signal: the first goal's `error_code=-4` while planning had already succeeded — planning
  failure and control failure are different numbers and should be read separately.
- prevention: harness skill macros (Phase 1) emit waypoint chains, never one large joint jump; the
  spike script now prints the initial joint vector before the first goal.
- tags: moveit, ros2-control, ur, trajectory, control-failure

---

### PF-0-14 · `config/scene_registry.yaml` placed the cubes 25 mm too high, so the first reset "failed"
- found_by: agent · step: 0.8 · date: 2026-12-14 · status: unreviewed
- cost: ~15 min · seen: 1 · severity: medium · transferable: yes
- symptom: `reset 1/10 rpc_ok=True worst_dpos=25.0mm ... red_cube:dpos=25.0mm` and `RESET_CHECK=FAIL
  verified=9/10`, while attempts 2–10 were `0.0mm`. `gz model -m red_cube -p` showed
  `[2.000000 -0.000000 0.772500]` but the registry said `z: 0.7975`.
- cause: two drifts of the same number. The registry (a hand estimate) wrote table top 0.75 +
  4.5 cm + 2.5 mm = 0.7975 instead of 0.75 + 2.25 cm = 0.7725; the world SDF copied that value, so
  each cube spawned 25 mm in the air, fell, and settled at 0.7725. A reset restores the *spawn* pose,
  so the check compared a falling cube against a settled contract value.
- fix: registry `initial_pose` `z` → `0.7725 / 0.7700 / 0.7750` and the three `<pose>` lines in
  `simulation/worlds/phase0_reset_world.sdf` to the same values, so the declared initial state is a
  resting state; `gz sdf --check` → `Valid.`; `RESET_CHECK=PASS verified=10/10`.
- earlier signal: one attempt failing with exactly one entity and exactly 25 mm — a round number that
  matches a cube half-edge plus a 2.5 mm habit, not a physics effect.
- prevention: the reset check reads the contract file, not the world; a contract that disagrees with
  the world fails the check by design.
- tags: gazebo, reset, contract, registry, calibration

---

### PF-0-15 · `pose/info` never bridged to `tf2_msgs/TFMessage`; read poses with `gz model -p` instead
- found_by: agent · step: 0.8 · date: 2026-12-14 · status: unreviewed
- cost: ~25 min · seen: 1 · severity: medium · transferable: yes
- symptom: `parameter_bridge` with
  `/world/phase0_reset_world/pose/info@tf2_msgs/msg/TFMessage` logged only
  `Creating ROS->GZ service bridge [/world/phase0_reset_world/control …]` and
  `Creating GZ->ROS Bridge: [/clock …]`; the ROS topic stayed silent, so the checker saw
  `missing_in_pose_info` for all 7 entities while the reset RPC itself returned `ok=True`.
- cause: the bridge silently skipped the `pose/info` entry (no error line). Not isolated further — the
  gz topic only advertises itself once something subscribes, and the bridge did not retry.
- fix: read poses without DDS: `gz model -m <name> -p` prints
  `- Pose [ XYZ (m) ] [ RPY (rad) ]:` followed by two numeric triplets, which the checker parses
  (`[2.000000 -0.000000 0.772500]` / `[0.000000 0.000000 0.150000]`). Reset still goes through the
  ROS service, so the control path stays exercised.
- earlier signal: the bridge's own startup log lists exactly which bridges it created — counting them
  against the requested list takes two seconds.
- prevention: `scripts/reset_check.sh` prints the `gz model` output for the first failing entity; the
  bridge is kept only for `/clock` and the control service.
- tags: ros_gz, bridge, tf2, gazebo, pose-readout

---

### PF-0-16 · A screen recording of WSLg is black, and libx264 refuses odd image heights
- found_by: agent · step: exit gate (clip) · date: 2026-12-14 · status: unreviewed
- cost: ~30 min · seen: 3 · severity: low · transferable: yes
- symptom: three failures in a row. (1) `ffmpeg -f x11grab -i :0.0` produced a 34 s clip whose frames
  were **pure black** apart from the drawtext overlay — the Gazebo window was alive on the same
  display. (2) A per-frame grab loop with `import -window "$WID"` hung forever because `$WID` was
  empty and `import` then waits for an interactive window pick (`pgrep` showed
  `import -window  -silent /tmp/clipframes/f_00001.png`). (3) Encoding 1000×845 PNGs failed:
  `[libx264 @ …] height not divisible by 2 (1000x845)`, which surfaced as
  `Error while filtering: Generic error in an external library` — a misleading message.
- cause: WSLg presents windows through D3D12 surfaces that the X root pixmap does not contain, so
  `x11grab` of `:0` sees nothing; `import` needs an explicit window id; yuv420p requires even
  dimensions.
- fix: poll `xwininfo -root -tree | grep -m1 'Gazebo Sim'` for the id, grab the window with
  `import -window <id>` at ~15 fps (646 frames), validate each PNG with `identify`, renumber
  contiguously, then encode with `-vf "scale=trunc(iw/2)*2:trunc(ih/2)*2,drawtext=…"` →
  `phase0_clip_7b7ab28.mp4`, 43.07 s, 1000×844, 646 frames, 369 KB.
- earlier signal: the first clip's 44 KB size for 34 s of a busy simulator was already too small; a
  mostly-static clip of a moving robot should be one to two orders of magnitude bigger.
- prevention: `scripts/` gets a `make_clip.sh` that asserts `nframes >= 10` and re-encodes only after
  `identify` passes; odd-sized windows are always scaled to even dimensions.
- tags: wslg, x11, ffmpeg, screenshot, video

---

### PF-0-17 · Controllers claimed the joints but nothing moved; JTC was the only actuating controller
- found_by: agent · step: 0.5 (item 3/4 rig) · date: 2026-12-14 · status: unreviewed
- cost: ~60 min · seen: 4 · severity: high · transferable: yes
- symptom: three controller configurations, all "active" with the command interface claimed
  (`ros2 control list_hardware_interfaces` → `right_finger_joint/position [available] [claimed]`),
  yet `ros2 topic echo /joint_states` kept returning `position: [0.0, 0.0, 0.0]`. With
  `position_controllers/GripperActionController` the goal was accepted
  (`[gripper_controller]: Received & accepted new action goal`) and then never produced a result;
  `ros2 action send_goal …` hung after `--- close ---`. With
  `position_controllers/JointGroupPositionController` on `lift_joint`, publishing
  `Float64MultiArray(data=[0.05])` also left the joint at `-1.2e-14`. The controller itself warned:
  `[WARN] [gripper_controller]: [Deprecated]: the 'position_controllers/GripperActionController' and
  'effort_controllers::GripperActionController' controllers are replaced by
  'parallel_gripper_controllers/GripperActionController' controller`.
- cause: two layers. (1) The deprecated gripper controller is non-functional in this Jazzy build
  (`ros2_controllers` 4.43.1); `parallel_gripper_controllers` has no Jazzy package
  (`apt-cache policy ros-jazzy-parallel-gripper-controllers` → no candidate). (2)
  `JointGroupPositionController` did not drive a prismatic joint on this `gz_ros2_control` setup,
  while `joint_trajectory_controller/JointTrajectoryController` did (the same controller type that
  smoke d used for the cart). The CLI `ros2 action send_goal` YAML also turned
  `joint_names: [lift_joint]` into a string, producing
  `[ERROR] [lift_controller]: Joints on incoming trajectory don't match the controller joints.`
- fix: both rig joints use `joint_trajectory_controller/JointTrajectoryController`, driven by
  `control_msgs/action/FollowJointTrajectory` goals built as real ROS messages (not CLI YAML):
  `right 0.0048↔0.0000`, `left 0.0048↔0.0000`, all goals `error_code=0`.
- earlier signal: a controller that reports `active` and claims the interface but leaves
  `/joint_states` unchanged for 1 s is not actuating — check the joint state, not the controller
  state. The deprecation warning is an explicit "this path is dead" signal.
- prevention: `scripts/spike_gripper_grasp.py` asserts the measured joint position after every goal;
  item 3 records the four goal results in `docs/gates/phase-0/spike_gripper.json`.
- tags: ros2_control, gz_ros2_control, gripper, action, jazzy

---

### PF-0-18 · mypy hook matched nothing (`Skipped`) because the `files` regex listed modules, not the package
- found_by: agent · step: 0.6 · date: 2026-12-14 · status: unreviewed
- cost: ~20 min · seen: 2 · severity: medium · transferable: yes
- symptom: `pre-commit run --all-files` ended with `mypy...Skipped` / `(no files to check)` while
  `pyproject.toml` declared `files = ["src/harness_core/harness_core"]`; the hook had
  `files: ^src/harness_core/harness_core/(metrics|plan|validate|policy|retrieval)/`, a list of
  subpackages that did not include the top-level `metrics.py` etc.
- cause: the hook-level `files` regex is a filter on changed paths; naming five subdirectories
  excluded every module at the package root, so mypy was never invoked.
- fix: `.pre-commit-config.yaml` → `files: ^src/harness_core/harness_core/.*\.py$`; re-run
  `pre-commit run --all-files` → `ruff Passed`, `ruff-format Passed`, `mypy Passed`.
- earlier signal: `Skipped (no files to check)` is a failure of the hook wiring, not a pass; treat
  "skipped" as red in CI.
- prevention: the CI lint job runs `pre-commit run --all-files --show-diff-on-failure`; a skipped
  hook is visible in the log and the gate records it.
- tags: pre-commit, mypy, ci, lint

---

### PF-0-19 · GitHub device flow is rate-limited (`slow_down`), and a successful authorization is lost if the gh process dies
- found_by: agent · step: GitHub publish · date: 2026-12-14 · status: unreviewed
- cost: ~50 min (unresolved) · seen: 6 · severity: high · transferable: yes
- symptom: `GH_PROMPT_DISABLED=1 gh auth login --hostname github.com --git-protocol https --web
  --scopes 'repo,workflow,read:org,gist'` printed a code, the Edge page accepted it once
  (`0336-7926`, account `SJT7D2H`, "Congratulations, you're all set!"), but the running gh process
  had already been killed with its tmux/`wsl -- bash -lc` session, so `gh auth status` said
  `You are not logged into any GitHub hosts` and `~/.config/gh` did not exist. Later codes
  (`97B2-2EDC`, `A919-4E00`, `172E-E6C7`, `9A11-DA5C`) all landed on
  `https://github.com/login/device/failure?reason=not_found`, and the log ended with
  `failed to authenticate via web browser: Too many requests have been made in the same timeframe.
  (slow_down)` followed by `DONE=True`.
- cause: the device-flow code is bound to the live gh polling session; gh exits on `slow_down`, and
  GitHub then invalidates the pending code. Backgrounding gh in tmux under `wsl -- bash -lc` also
  loses the process when the WSL session ends (PF-0-02).
- fix: not fixed yet. A single foreground gh run, entered within the code lifetime, is required;
  otherwise a PAT (`repo` + `workflow`) or an SSH key plus a web-created empty repository is the
  fallback. Do not create a PAT without the owner's consent.
- earlier signal: the first authorization succeeded but `gh auth status` was never checked
  immediately afterwards; one `gh auth status` would have shown the token was never written.
- prevention: after any device authorization, the first command is `gh auth status`; the publish
  step is not marked done until it prints the account.
- tags: github, gh, auth, device-flow, rate-limit

---

### PF-0-20 · `time.sleep()` around a goal read a stale `/joint_states` sample and made a moving lift look frozen
- found_by: agent · step: 0.5 (item 4 rig) · date: 2026-12-14 · status: unreviewed
- cost: ~25 min · seen: 3 · severity: medium · transferable: yes
- symptom: after `send_goal` for `lift_joint` to `0.05`, the script slept 1.5 s and printed
  `after lift: {'lift_joint': -1.235652477327965e-14}`, apparently proving the lift never moved.
  At the same moment `gz model -m gripper_rig -l gripper_body` printed
  `- Pose [ XYZ (m) ] … [0.000000 0.000000 0.170000]` — the body was 50 mm higher (0.12 → 0.17).
- cause: the subscription callback only runs inside `rclpy.spin_once`/`spin_until_future_complete`;
  `time.sleep()` does not spin, so `latest` stayed at the pre-goal value. The first goal's
  `spin_until_future_complete` had already returned before the trajectory finished, and the later
  read never refreshed.
- fix: `spin_for(seconds)` loops `rclpy.spin_once(timeout_sec=0.05)` until the deadline;
  `wait_until(joint, predicate)` polls the measured position before declaring a state.
- earlier signal: a joint state that is bit-identical to the previous sample across a commanded
  move is stale, not physics.
- prevention: the spike script reads positions only through `spin_for`; the JSON stores the
  measured `finger_after_close` next to every trial.
- tags: rclpy, executor, joint-states, timing

---

### PF-0-21 · `set_pose` teleports position but keeps velocity; a cube that had fallen off the table kept falling after reset
- found_by: agent · step: 0.5 (item 4 rig) · date: 2026-12-14 · status: unreviewed
- cost: ~20 min · seen: 2 · severity: medium · transferable: yes
- symptom: trial log `trial 1: start=-3.4000 …`, and `gz model -m cube -p` later returned
  `[0.000000 -2952.900000 -6211.920000]`. The cube had been moved to `y=0.20` (the table is
  0.40 × 0.40 m, so that is its edge), fell, and every `set_pose` to `(0, 0, 0.0225)` restored the
  position but not the downward velocity — it left again immediately.
- cause: `/world/gripper_rig/set_pose` (`gz.msgs.Pose`) sets pose only; linear/angular velocity
  survive. A fast-falling body therefore cannot be reset this way, and an edge placement silently
  drops it off the table.
- fix: reset by removing and re-creating the entity:
  `gz service -s /world/gripper_rig/remove --reqtype gz.msgs.Entity --reptype gz.msgs.Boolean
  --req 'name: "cube", type: 2'` then
  `ros2 run ros_gz_sim create -world gripper_rig -name cube -file simulation/gripper_rig/cube.sdf
  -x 0 -y 0 -z 0.0225` → cube rests at `0.0239`. All five trials then start at `0.0245–0.0246`.
- earlier signal: `start=-3.4` at a pose that was just teleported to `0.0225` means the reset did
  not include velocity.
- prevention: `create_cube()`/`remove_cube()` are the only reset path; the SDF cube is spawned
  inside the table, never at its edge.
- tags: gazebo, set_pose, physics, reset, cube

---

### PF-0-22 · `ros2 control` lost the controller-manager service; RTPS reported a payload/history mismatch
- found_by: agent · step: 0.5 (item 4 rig) · date: 2026-12-14 · status: unreviewed
- cost: ~20 min · seen: 2 · severity: medium · transferable: yes
- symptom: `ros2 control list_controllers` printed only
  `[INFO] [_ros2cli_6984]: waiting for service /controller_manager/list_controllers to become
  available...` while the controllers were running; the launch log carried
  `[RTPS_READER_HISTORY Error] Change payload size of '24' bytes is larger than the history payload
  size of '11' bytes and cannot be resized. -> Function can_change_be_added_nts`.
- cause: default Fast DDS discovery in this WSL instance is unreliable (PF-0-04); the controller
  manager was alive in the Gazebo process but its service was not discoverable from a new CLI node.
- fix: export `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp` and
  `ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST` for the launch **and** every client; then
  `ros2 control list_controllers` returns all three controllers `active` in under 10 s.
- earlier signal: any `waiting for service … to become available` longer than a few seconds on a
  live controller manager is discovery, not a missing node.
- prevention: `scripts/restart_rig.sh` exports both variables before `ros2 launch`; probes use the
  same two exports.
- tags: ros2, dds, cyclone, discovery, controller-manager

---

### PF-0-23 · Gazebo rejected the finger links with `invalid inertia`; the three moments violated the triangle inequality
- found_by: agent · step: 0.5 (item 3/4 rig) · date: 2026-12-14 · status: unreviewed
- cost: ~10 min · seen: 1 · severity: low · transferable: yes
- symptom: `[Err] [UserCommands.cc:927] Error Code 19: Msg: A link named finger_left has invalid
  inertia.` and the same for `finger_right`; the model spawned but the controller manager never
  came up.
- cause: the hand-written inertia `ixx=0.00002, iyy=0.000028, izz=0.000005` fails the physical
  constraint `ixx + izz >= iyy` (`2e-5 + 5e-6 = 2.5e-5 < 2.8e-5`). A 0.02 × 0.012 × 0.08 m box at
  0.05 kg gives `ixx=2.72e-5, iyy=2.83e-5, izz=2.27e-6`.
- fix: use the box formulas `m/12·(b²+c²)` etc.; after the correction the spawn log has no inertia
  errors and `gz_ros2_control` loads.
- earlier signal: one `Err` line during spawn is enough — Gazebo does not say which inequality
  failed, but the numbers are checkable by hand.
- prevention: link inertias are computed, not guessed; the rig URDF is kept next to `cube.sdf` and
  re-spawned by `scripts/restart_rig.sh`.
- tags: gazebo, urdf, inertia, physics

---

### PF-0-24 · Headless UR5e scene segfaults inside `GazeboSimSystem::write` before any `/clock` sample
- found_by: agent · step: 0.5 (item 5, arm scene) · date: 2026-12-14 · status: unreviewed
- cost: ~15 min (unresolved) · seen: 1 · severity: medium · transferable: yes
- symptom: `ros2 launch ur_simulation_gz ur_sim_control.launch.py ur_type:=ur5e gazebo_gui:=false
  launch_rviz:=false` died after the first controller write:
  `[gazebo-5] #0 Object "/opt/ros/jazzy/lib/libgz_hardware_plugins.so" … in
  gz_ros2_control::GazeboSimSystem::write(...)` then
  `[gazebo-5] Segmentation fault (Address not mapped to object [0x8])` and
  `[ERROR] [gazebo-5]: process has died [pid 12057, exit code 139, cmd 'ruby … gz sim -s -r -v 4
  empty.sdf --force-version 8']`. The spawner then failed three times:
  `Failed getting a result from calling /controller_manager/switch_controller in 10.0` /
  `RuntimeError: Could not successfully call service /controller_manager/switch_controller after 3
  attempts`. `scripts/spike_rtf_ur.py` printed `FAIL: no /clock samples`.
- cause: not isolated. The crash is in the hardware write path of `gz_ros2_control` with the stock
  `ur_gz.urdf.xacro` and `scaled_joint_trajectory_controller`, not in the RTF probe. It may be
  specific to the headless (`-s`) path or to this Jazzy/Harmonic build; the GUI path was not tried.
- fix: not fixed. Item 5 stays measured on the headless `gz_ros2_control` cart scene (`rtf=1.03`,
  120 s), and the arm-scene number is carried as an open Phase 1A item.
- earlier signal: the crash stack names `GazeboSimSystem::write` as frame #0, so the fault is in the
  control write, not in spawning or the world.
- prevention: `scripts/spike_rtf_ur.sh` keeps the launch log in `.tmp/ur_rtf.log`; the gate records
  the caveat instead of silently substituting the cart number.
- tags: ur5e, gz_ros2_control, segfault, headless, rtf

---

### PF-0-25 · Every automated GitHub auth path dead-ended; a repo-scoped deploy key was the working door
- found_by: agent · step: 0.6 (publish) · date: 2026-12-14 · status: unreviewed
- cost: ~4 h over several sessions · seen: 6 device codes · severity: medium · transferable: yes
- symptom: three independent failures.
  1. The GitHub connector's tools never mounted: `tool_search` returned no usable schema and every
     `execute_defer_tool` call answered `Tool not found`.
  2. `GH_PROMPT_DISABLED=1 gh auth login --hostname github.com --git-protocol https --web --scopes
     'repo,workflow,read:org,gist'` printed a device code but exited immediately with
     `! Too many requests have been made in the same timeframe.` (`slow_down`, `EXIT=1`).
     Codes tried: `0336-7926`, `97B2-2EDC`, `A919-4E00`, `172E-E6C7`, `9A11-DA5C`, `AAA5-BBF3`;
     `gh auth status` always said `You are not logged into any GitHub hosts.`
  3. Desktop control returned `CU_PAUSED: Wait for explicit user resume` until the user re-authorised.
- cause: the connector was `auth_status: ready` but its tools were not exposed to this runtime; the
  device-flow endpoint rate-limited this IP/account after the repeated logins; the first code was
  authorised in Edge but the `gh` process had already been killed, so the token never landed in
  `~/.config/gh`.
- fix: stop using OAuth and publish with a **repo-scoped Ed25519 deploy key (write)** created in the
  browser UI:
  `ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_harness -N "" -C "harness-deploy-key"`;
  add it at `https://github.com/SJT7D2H/embodied_agent_harness/settings/keys/new` with
  *Allow write access*; then
  `git remote add origin git@github.com:SJT7D2H/embodied_agent_harness.git`,
  `git config core.sshCommand "ssh -i /home/sjt/.ssh/id_ed25519_harness -o IdentitiesOnly=yes"`,
  `git push -u origin main`. First push: `4ee517a`.
- earlier signal: a `slow_down` response means the device flow is closed for that window; retrying
  with a fresh code cannot succeed and only extends the block.
- prevention: for a single-repository publish prefer a deploy key over a PAT/device flow; keep the
  key passphrase-less only because it is repository-scoped, and delete it in the UI when done.
- tags: github, auth, gh-cli, deploy-key, desktop-control

---

### PF-0-26 · CI build-test died on `Invalid email "sjt@localhost"` in `package.xml`
- found_by: agent · step: 0.6 (publish) · date: 2026-12-14 · status: unreviewed
- cost: ~20 min · seen: 1 · severity: low · transferable: yes
- symptom: run `49208912013` on `4ee517a`, job `build-test`, step
  `Run ros-tooling/action-ros-ci@v0.4` (17 s):
  `Invalid email "sjt@localhost" for person "SJT"`
  `Error(s) in package '/home/runner/work/embodied_agent_harness/embodied_agent_harness/ros_ws/src/nvzr8xa0i9/embodied_agent_harness/src/harness_core/./package.xml':`
  `The process '/usr/bin/bash' failed with exit code 1`
  The lint job passed (28 s); only the ROS job failed.
- cause: `catkin_pkg` validates the maintainer address and rejects a bare `localhost` domain. The
  local `pre-commit` hooks never parse `package.xml`, so only `rosdep install` inside CI saw it.
- fix: `src/harness_core/package.xml` now uses
  `<maintainer email="SJT7D2H@users.noreply.github.com">SJT</maintainer>` (commit `adb654f`); run
  `49209951473` on `adb654f` is green (`build-test` 3m12s, `lint` 29s).
- earlier signal: `colcon list --paths-only --packages-up-to harness_core` printed the same
  `Invalid email` warning locally before any push.
- prevention: run `colcon list` in the workspace before pushing a new package; treat its
  `WARNING:colcon.colcon_core.package_identification` lines as build blockers.
- tags: ci, package.xml, catkin_pkg, rosdep, github-actions

---

### PF-0-27 · Edge address-bar typing was truncated by autocomplete; stale AX indices failed with `0x80040201`
- found_by: agent · step: 0.6 (publish) · date: 2026-12-14 · status: unreviewed
- cost: ~15 min · seen: 4 · severity: low · transferable: yes
- symptom: after `Ctrl+L` + `typeText` the edit held only a prefix, e.g.
  `https://github.com/SJT7D2H/embodied_agent_harness/s` or
  `https://github.com/SJT7D2H/embodied_agent_harness/actions/runs/49208912013` when the intended URL
  ended in `/job/151383730612`; `Return` then loaded the wrong page. Clicking a link produced
  `Read click target control type: HRESULT: 0x80040201 (verbatim localized message, escaped to keep this repository English-only: `\u4e8b\u4ef6\u65e0\u6cd5\u8c03\u7528\u4efb\u4f55\u8ba2\u9605\u6237`, i.e. "the event cannot call any subscribers")`; focusing the same
  element produced `ELEMENT_INVALID: SetFocus returned UIA_E_ELEMENTNOTAVAILABLE (0x80040201)`.
- cause: Edge's address-bar suggestion list consumes keystrokes while typing, and AX element indices
  are invalidated by every navigation; the old index pointed at a destroyed node.
- fix: re-read the tree after each navigation (`getState({ disableDiffing: true })`), click the
  address edit, `setValue` the complete URL, press `Return`; prefer in-page links or a fresh state
  before clicking. Page was reached at
  `https://github.com/SJT7D2H/embodied_agent_harness/actions/runs/49208912013/job/151383730612`.
- earlier signal: if the address text in the returned state is shorter than what was typed, stop and
  reset the field instead of pressing `Return`.
- prevention: treat AX indices as valid only for the state snapshot that produced them; verify the
  address-bar `Value` before submitting.
- tags: edge, desktop-control, accessibility-tree, navigation

---

### PF-0-28 · Switching the UR5e scene from headless to GUI replaced one crash with another
- found_by: agent · step: 0.5 (spike item 5) · date: 2026-12-14 · status: unreviewed
- cost: ~12 min · seen: 1 · severity: medium · transferable: yes
- symptom: the arm-scene RTF was retried with `gazebo_gui:=true` to dodge PF-0-24. The launch got
  further (`gz sim` loaded `empty.sdf`, `gz_ros_control` loaded the controller manager, joints
  appeared with `found initial value`), then the process aborted:
  `#4 ... libQt5Quick.so.5 ... QSGRenderLoop::handleContextCreationFailure(QQuickWindow*)`,
  `#3 ... QMessageLogger::fatal`, `Aborted (Signal sent by tkill() 603 1000)`;
  the probe that followed printed `FAIL: no /clock samples`;
  `[controller_manager]: Switch controller timed out after 5 seconds!` and
  `[spawner_joint_state_broadcaster]: Failed to activate controller : joint_state_broadcaster`.
- cause: Qt 5 Quick cannot create an OpenGL context through the WSLg D3D12 path for this window, and
  the abort kills the whole `gz sim` process, so no server is left to publish `/clock`. This is a
  different failure from PF-0-24 (which dies inside `GazeboSimSystem::write`); the GUI flag is not a
  workaround for it.
- fix: none. Both paths are recorded; the arm-scene RTF stays open and moves to Phase 1A together with
  the arm integration, as the roadmap candidate-B fallback allows (`02` §1, timebox and fallback).
- earlier signal: `gz sim` starting under WSLg is not evidence that the Qt Quick window will survive;
  the abort happens on the first expose event, after the server has already printed its
  "Create service on ..." lines, so the log looks healthy for ~2 s before dying.
- prevention: for RTF and any other headless-sensitive measurement, run `gz sim -s -r`; if a scene is
  known to crash there, do not spend the timebox re-running it with the GUI.
- tags: gazebo-gui, wslg, qt5, opengl, rtf, crash