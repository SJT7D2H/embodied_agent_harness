#!/usr/bin/env python3
"""Phase 0 · 0.5 spike item 3 (mechanism only) — open and close a two-finger gripper.

The demo gripper is driven by a `forward_command_controller` on `/gripper_controller/commands`
(position interface). The vendor Robotiq 2F-85 *action* interface is not integrated yet, so this
proves the mechanism + controller path, not the vendor API (see ADR-002).
"""

from __future__ import annotations

import sys
import time

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64MultiArray

OPEN = 0.04
CLOSED = 0.0


class GripperSpike(Node):
    def __init__(self) -> None:
        super().__init__("spike_gripper")
        self.joints: dict[str, float] = {}
        self.pub = self.create_publisher(Float64MultiArray, "/gripper_controller/commands", 10)
        self.create_subscription(JointState, "/joint_states", self.on_joint_state, 20)

    def on_joint_state(self, msg) -> None:  # noqa: ANN001
        for name, pos in zip(msg.name, msg.position, strict=False):
            self.joints[name] = pos

    def spin_for(self, seconds: float) -> None:
        end = time.time() + seconds
        while time.time() < end:
            rclpy.spin_once(self, timeout_sec=0.02)

    def command(self, value: float, settle: float) -> None:
        msg = Float64MultiArray()
        msg.data = [value]
        end = time.time() + settle
        while time.time() < end:
            self.pub.publish(msg)
            self.spin_for(0.1)
        self.spin_for(1.0)


def main() -> int:
    rclpy.init()
    node = GripperSpike()
    end = time.time() + 20
    while "right_finger_joint" not in node.joints and time.time() < end:
        node.spin_for(0.1)
    if "right_finger_joint" not in node.joints:
        print("SPIKE_ITEM3=FAIL reason=no_joint_states")
        return 1

    node.command(OPEN, 1.0)
    opened = node.joints.get("right_finger_joint", 0.0)
    left_open = node.joints.get("left_finger_joint", 0.0)
    node.command(CLOSED, 1.0)
    closed = node.joints.get("right_finger_joint", 0.0)
    left_closed = node.joints.get("left_finger_joint", 0.0)

    print(f"open: right={opened:.4f} left={left_open:.4f} (command {OPEN})")
    print(f"closed: right={closed:.4f} left={left_closed:.4f} (command {CLOSED})")
    moved = abs(opened - closed) > 0.01
    # the mimic joint is defined as left = right + 0.05, so the offset must stay constant
    mimic = abs((left_open - opened) - (left_closed - closed)) < 0.005
    print(f"SPIKE_ITEM3={'PASS' if moved and mimic else 'FAIL'} (moved={moved} mimic={mimic})")
    node.destroy_node()
    rclpy.shutdown()
    return 0 if (moved and mimic) else 1


if __name__ == "__main__":
    sys.exit(main())
