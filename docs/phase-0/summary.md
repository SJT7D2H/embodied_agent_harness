# Phase 0 — summary for review

**What was done.** The ROS 2 Jazzy + Gazebo Harmonic 8.15.0 toolchain was brought up on this machine;
the experiment contract and scene registry were written; the repository skeleton (ruff, mypy,
pre-commit, GitHub Actions) was created; six smoke tests, a 10/10 reset verification and one robot
spike were run, each with evidence and 16 recorded pitfalls.

**Result.** Smoke a–f all pass; resets 10/10 (7 entities, 5 mm / 0.01 rad); spike items 1, 2 and 5 pass,
item 3 passes as a mechanism (the vendor action interface is not wired yet), item 4 (five grasp trials)
was not run at the time of this snapshot. The robot is candidate B: diff-drive base + UR5e + Robotiq
2F-85, base and arm validated separately, integration moved to Phase 1A.

**Known limits (stated, not hidden).**
1. Fast DDS node discovery is completely broken in this WSL instance; CycloneDDS makes smoke a pass in
   11 s (PF-0-04).
2. "CI green on main" is proven only by the workflow run linked from the gate file; local `colcon
   build`, `colcon test` (11/11), `pytest` (11 passed) and `pre-commit` (ruff, ruff-format, mypy all
   pass) are recorded separately.
3. `ur_sim_control.launch.py` has no headless switch, so the first RTF measurement was taken on the
   headless `gz_ros2_control` cart scene: `rtf=1.03` over 120 s.

**Next (first task of Phase 1A).** Mount the Robotiq 2F-85 on the UR5e — one URDF, one MoveIt config,
one `ros2_control` set — then run spike item 4 (five grasp trials) and freeze ADR-003 (grasp-fidelity
rung).
