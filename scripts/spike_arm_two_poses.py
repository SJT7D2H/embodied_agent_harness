#!/usr/bin/env python3
"""Phase 0 · 0.5 spike item 2 — plan and execute two named joint poses with MoveIt.

Each pose is sent as a MoveGroup action goal with joint constraints; after the trajectory ends the
actual joint values are read from `/joint_states` and compared with the target.
"""

from __future__ import annotations

import sys
import time

import rclpy
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import Constraints, JointConstraint, MotionPlanRequest
from rclpy.action import ActionClient
from rclpy.node import Node
from sensor_msgs.msg import JointState

POSE_A = {
    "shoulder_pan_joint": 0.0,
    "shoulder_lift_joint": -1.2,
    "elbow_joint": 0.8,
    "wrist_1_joint": -1.0,
    "wrist_2_joint": 0.0,
    "wrist_3_joint": 0.0,
}
POSE_B = {
    "shoulder_pan_joint": 0.6,
    "shoulder_lift_joint": -0.9,
    "elbow_joint": 0.4,
    "wrist_1_joint": -1.4,
    "wrist_2_joint": 0.3,
    "wrist_3_joint": -0.3,
}


class ArmSpike(Node):
    def __init__(self) -> None:
        super().__init__("spike_arm")
        self.joints: dict[str, float] = {}
        self.client = ActionClient(self, MoveGroup, "/move_action")
        self.create_subscription(JointState, "/joint_states", self.on_joint_state, 20)

    def on_joint_state(self, msg) -> None:  # noqa: ANN001
        for name, pos in zip(msg.name, msg.position, strict=False):
            self.joints[name] = pos

    def spin_for(self, seconds: float) -> None:
        end = time.time() + seconds
        while time.time() < end:
            rclpy.spin_once(self, timeout_sec=0.02)

    def goto(self, target: dict[str, float], label: str) -> bool:
        req = MotionPlanRequest()
        req.group_name = "ur_manipulator"
        req.num_planning_attempts = 5
        req.allowed_planning_time = 10.0
        req.max_velocity_scaling_factor = 0.2
        req.max_acceleration_scaling_factor = 0.2
        constraints = Constraints()
        for name, value in target.items():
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
        send = self.client.send_goal_async(goal)
        end = time.time() + 30
        while not send.done() and time.time() < end:
            self.spin_for(0.05)
        handle = send.result()
        if handle is None or not handle.accepted:
            print(f"{label}: goal rejected")
            return False
        result = handle.get_result_async()
        end = time.time() + 120
        while not result.done() and time.time() < end:
            self.spin_for(0.05)
        if not result.done():
            print(f"{label}: no result in 120 s")
            return False
        code = result.result().result.error_code.val
        self.spin_for(2.0)
        worst = max(
            (abs(self.joints.get(name, 99.0) - value) for name, value in target.items()),
            default=99.0,
        )
        print(f"{label}: error_code={code} worst_joint_error={worst:.4f} rad")
        return code == 1 and worst <= 0.02


def main() -> int:
    rclpy.init()
    node = ArmSpike()
    if not node.client.wait_for_server(timeout_sec=60.0):
        print("SPIKE_ITEM2=FAIL reason=no_move_action_server")
        return 1
    end = time.time() + 20
    while not node.joints and time.time() < end:
        node.spin_for(0.1)

    ok_a = node.goto(POSE_A, "pose A")
    ok_b = node.goto(POSE_B, "pose B")
    print(f"SPIKE_ITEM2={'PASS' if ok_a and ok_b else 'FAIL'} (A={ok_a} B={ok_b})")
    node.destroy_node()
    rclpy.shutdown()
    return 0 if (ok_a and ok_b) else 1


if __name__ == "__main__":
    sys.exit(main())
