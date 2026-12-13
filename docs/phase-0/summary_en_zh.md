# Phase 0 — summary for review（中英对照 · bilingual）

## 中文

**做了什么。** 在这台机器上把 ROS 2 Jazzy + Gazebo Harmonic 8.15.0 的工具链跑通，写了实验契约与场景
注册表，搭好仓库骨架（ruff / mypy / pre-commit / GitHub Actions），做了六个冒烟测试、10 次复位验证、
一次机器人选型 spike，并留下每一条证据与 16 条踩坑记录。

**结论。** 冒烟 a–f 全部通过；复位 10/10 通过（7 个实体，5 mm / 0.01 rad）；spike 第 1、2、5 项通过，
第 3 项（夹爪机构）通过但厂商 action 接口未接入，第 4 项（抓取 5 次）未做。机器人选 B：
diff-drive 底盘 + UR5e + Robotiq 2F-85，底盘与机械臂分别验证通过，整机集成进入阶段 1A。

**关键限制（如实记录）。**
1. 本机 WSL 里 Fast DDS 的节点发现完全失效，改用 CycloneDDS 后 11 秒通过冒烟 a（PF-0-04）。
2. GitHub 上没有可用的凭据（无 `gh`、无 git 身份、无 SSH key），因此"CI green on main"**没有被证明**；
   本地 `colcon build`、`colcon test`（11/11）、`pytest`（11 passed）、`pre-commit`（ruff 通过、mypy 跳过）
   都有记录。
3. `ur_sim_control.launch.py` 没有 headless 开关，所以 RTF 是在同一套 `gz_ros2_control` 的无头 cart 场景
   上量的：`rtf=1.03`（120 s）。机械臂场景的 RTF 待阶段 1A 补测。

**下一步（阶段 1A 第一件事）。** 把 Robotiq 2F-85 装到 UR5e 上：一份 URDF、一份 MoveIt 配置、一套
`ros2_control`；随后补做 spike 第 4 项（5 次抓取），据此定稿 ADR-003（抓取保真度档位）。

## English

**What was done.** The ROS 2 Jazzy + Gazebo Harmonic 8.15.0 toolchain was brought up on this machine;
the experiment contract and scene registry were written; the repository skeleton (ruff, mypy,
pre-commit, GitHub Actions) was created; six smoke tests, a 10/10 reset verification and one robot
spike were run, each with evidence and 16 recorded pitfalls.

**Result.** Smoke a–f all pass; resets 10/10 (7 entities, 5 mm / 0.01 rad); spike items 1, 2 and 5 pass,
item 3 passes as a mechanism (the vendor action interface is not wired yet), item 4 (five grasp trials)
was not run. The robot is candidate B: diff-drive base + UR5e + Robotiq 2F-85, base and arm validated
separately, integration moved to Phase 1A.

**Known limits (stated, not hidden).**
1. Fast DDS node discovery is completely broken in this WSL instance; CycloneDDS makes smoke a pass in
   11 s (PF-0-04).
2. No GitHub credentials exist here (no `gh`, no git identity, no SSH key), so "CI green on main" is
   **not proven**; local `colcon build`, `colcon test` (11/11), `pytest` (11 passed) and `pre-commit`
   (ruff pass, mypy skipped) are recorded.
3. `ur_sim_control.launch.py` has no headless switch, so the RTF was measured on the headless
   `gz_ros2_control` cart scene: `rtf=1.03` over 120 s. The arm-carrying scene RTF is pending.

**Next (first task of Phase 1A).** Mount the Robotiq 2F-85 on the UR5e — one URDF, one MoveIt config,
one `ros2_control` set — then run spike item 4 (five grasp trials) and freeze ADR-003 (grasp-fidelity
rung).
