# Phase 0 — summary for review

**What was done.** The ROS 2 Jazzy + Gazebo Harmonic 8.15.0 toolchain was brought up on this machine;
the experiment contract and scene registry were written; the repository skeleton (ruff, mypy,
pre-commit, GitHub Actions) was created; six smoke tests, a 10/10 reset verification and one robot
spike were run, each with evidence and 28 recorded pitfalls. The repository is public at
<https://github.com/SJT7D2H/embodied_agent_harness> and CI is green on `adb654f`
(run `49209951473`: `lint` 29 s, `build-test` 3m12s).

**Result.** Smoke a–f all pass; resets 10/10 (7 entities, 5 mm / 0.01 rad); spike items 1, 2, 3 pass
and item 4 is 5/5: five grasp trials on an isolated Robotiq-pattern gripper, each lifting a
45 mm / 80 g cube by 0.0511–0.0512 m and holding it for 10 s with 0.0000 m slip. Item 5 passes on the
base scene only (`rtf=1.03`); the arm scene has no RTF. The robot is candidate
B: diff-drive base + UR5e + Robotiq 2F-85, base, arm and gripper validated separately; arm integration
is the first task of Phase 1A.

**Known limits (stated, not hidden).**
1. Fast DDS node discovery is completely broken in this WSL instance; CycloneDDS makes smoke a pass in
   11 s (PF-0-04).
2. CI is green, but only after one failure: the first run (`4ee517a`) rejected
   `sjt@localhost` as a `package.xml` maintainer email (PF-0-26); `adb654f` fixed it and both
   jobs now pass. The publish path is a repo-scoped deploy key, not a PAT (PF-0-25, ADR-010).
   Local `colcon build`, `colcon test` (11/11), `pytest` (11 passed) and `pre-commit` (ruff,
   ruff-format, mypy all pass) are recorded separately.
3. The arm scene cannot produce an RTF at all: headless it segfaults in `GazeboSimSystem::write`
   before the first `/clock` sample (PF-0-24), and with the GUI it aborts in the Qt Quick context
   creation under WSLg (PF-0-28). The RTF number is therefore taken on the headless
   `gz_ros2_control` cart scene: `rtf=1.03` over 120 s. Item 5 is base-only, not robot-wide.
4. The Phase 0 commits were pushed straight to `main`; no pull request preceded them, which is one
   line of `02` §0.4 that this phase does not meet retroactively. The PR lane opens with #1 and every
   later change goes through it.

**Next (first task of Phase 1A).** Mount the Robotiq 2F-85 on the UR5e — one URDF, one MoveIt config,
one `ros2_control` set — then repeat the five grasp trials on the assembled robot and freeze ADR-003
(grasp-fidelity rung). The isolated rig and its numbers are the baseline for that comparison.
