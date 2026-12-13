#!/usr/bin/env python3
"""Phase 0 · smoke f — UR5e + MoveIt + Gazebo: plan and execute one joint-space motion.

Uses the MoveGroup action interface (`/move_action`) so no RViz interaction is needed.
"""

from __future__ import annotations

import sys
import time

import rclpy
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, JointConstraint, MotionPlanRequest
from rclpy.action import ActionClient
from rclpy.node import Node

JOINT_TARGET = {
    "shoulder_pan_joint": 0.0,
    "shoulder_lift_joint": -1.2,
    "elbow_joint": 0.8,
    "wrist_1_joint": -1.0,
    "wrist_2_joint": 0.0,
    "wrist_3_joint": 0.0,
}


def main() -> int:
    rclpy.init()
    node = Node("smoke_f_client")
    client = ActionClient(node, MoveGroup, "/move_action")
    t0 = time.time()

    if not client.wait_for_server(timeout_sec=60.0):
        print("SMOKE_F=FAIL reason=no_move_action_server")
        return 1
    print(f"move_action available after {time.time() - t0:.1f}s")

    req = MotionPlanRequest()
    req.group_name = "ur_manipulator"
    req.num_planning_attempts = 5
    req.allowed_planning_time = 10.0
    req.max_velocity_scaling_factor = 0.3
    req.max_acceleration_scaling_factor = 0.3

    constraints = Constraints()
    for name, value in JOINT_TARGET.items():
        jc = JointConstraint()
        jc.joint_name = name
        jc.position = value
        jc.tolerance_above = 0.01
        jc.tolerance_below = 0.01
        jc.weight = 1.0
        constraints.joint_constraints.append(jc)
    req.goal_constraints.append(constraints)

    goal = MoveGroup.Goal()
    goal.request = req
    goal.planning_options.plan_only = False

    send = client.send_goal_async(goal)
    end = time.time() + 30
    while not send.done() and time.time() < end:
        rclpy.spin_once(node, timeout_sec=0.05)
    handle = send.result()
    if handle is None or not handle.accepted:
        print("SMOKE_F=FAIL reason=goal_rejected")
        return 1
    print("goal accepted by move_group")

    result = handle.get_result_async()
    end = time.time() + 120
    while not result.done() and time.time() < end:
        rclpy.spin_once(node, timeout_sec=0.05)
    if not result.done():
        print("SMOKE_F=FAIL reason=no_result_within_120s")
        return 1

    wrapped = result.result().result
    code = wrapped.error_code.val
    traj_points = len(wrapped.planned_trajectory.joint_trajectory.points)
    elapsed = time.time() - t0
    print(f"error_code.val={code} (1 == SUCCESS)")
    print(f"planned_trajectory_points={traj_points}")
    print(f"SMOKE_F_ELAPSED_S={elapsed:.1f}")
    ok = code == 1 and traj_points > 0
    print(f"SMOKE_F={'PASS' if ok else 'FAIL'}")
    node.destroy_node()
    rclpy.shutdown()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
