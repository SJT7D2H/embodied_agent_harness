#!/usr/bin/env python3
"""Phase 0 · smoke d — ros2_control in Gazebo, both demo shapes.

mode=diff_drive : publish TwistStamped on the controller's cmd_vel for 2 s, compare odometry.
mode=cart       : send one FollowJointTrajectory goal and check the joint actually moved.
"""

from __future__ import annotations

import math
import sys
import time

import rclpy
from control_msgs.action import FollowJointTrajectory
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from rclpy.action import ActionClient
from rclpy.node import Node
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectoryPoint


class Probe(Node):
    def __init__(self, mode: str) -> None:
        super().__init__(f"smoke_d_{mode}")
        self.mode = mode
        self.odom = None
        self.joints = None
        if mode == "diff_drive":
            self.pub = self.create_publisher(
                TwistStamped, "/diff_drive_base_controller/cmd_vel", 10
            )
            self.create_subscription(Odometry, "/diff_drive_base_controller/odom", self.on_odom, 10)
        else:
            self.jtc = ActionClient(
                self, FollowJointTrajectory, "/joint_trajectory_controller/follow_joint_trajectory"
            )
            self.create_subscription(JointState, "/joint_states", self.on_joints, 10)

    def on_odom(self, msg) -> None:  # noqa: ANN001
        self.odom = msg

    def on_joints(self, msg) -> None:  # noqa: ANN001
        self.joints = msg

    def spin_for(self, seconds: float) -> None:
        end = time.time() + seconds
        while time.time() < end:
            rclpy.spin_once(self, timeout_sec=0.02)


def run_diff_drive(node: Probe, speed: float, duration: float) -> int:
    deadline = time.time() + 20
    while node.odom is None and time.time() < deadline:
        node.spin_for(0.1)
    if node.odom is None:
        print("SMOKE_D_DIFF_DRIVE=FAIL reason=no_odom")
        return 1

    start = node.odom.pose.pose.position
    t_start = time.time()
    while time.time() - t_start < duration:
        msg = TwistStamped()
        msg.header.stamp = node.get_clock().now().to_msg()
        msg.twist.linear.x = speed
        node.pub.publish(msg)
        node.spin_for(0.05)
    # command zero so the controller stops cleanly
    for _ in range(5):
        msg = TwistStamped()
        msg.header.stamp = node.get_clock().now().to_msg()
        node.pub.publish(msg)
        node.spin_for(0.05)

    end = node.odom.pose.pose.position
    travelled = math.hypot(end.x - start.x, end.y - start.y)
    expected = speed * duration
    print(f"odom_start=({start.x:.3f},{start.y:.3f}) odom_end=({end.x:.3f},{end.y:.3f})")
    print(f"travelled_m={travelled:.3f} expected_m={expected:.3f}")
    ok = abs(travelled - expected) <= 0.10 * expected + 0.05
    print(f"SMOKE_D_DIFF_DRIVE={'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def run_cart(node: Probe) -> int:
    deadline = time.time() + 20
    while node.joints is None and time.time() < deadline:
        node.spin_for(0.1)
    if node.joints is None:
        print("SMOKE_D_CART=FAIL reason=no_joint_states")
        return 1

    name = node.joints.name[0]
    start = node.joints.position[0]
    print(f"joint={name} start={start:.4f} controllers_available={node.jtc.wait_for_server(20.0)}")
    if not node.jtc.wait_for_server(10.0):
        print("SMOKE_D_CART=FAIL reason=no_jtc_action_server")
        return 1

    goal = FollowJointTrajectory.Goal()
    goal.trajectory.joint_names = [name]
    target = start + 0.2
    first = JointTrajectoryPoint()
    first.positions = [start]
    first.time_from_start.sec = 0
    second = JointTrajectoryPoint()
    second.positions = [target]
    second.time_from_start.sec = 2
    goal.trajectory.points = [first, second]

    send = node.jtc.send_goal_async(goal)
    end = time.time() + 10
    while not send.done() and time.time() < end:
        node.spin_for(0.05)
    handle = send.result()
    if handle is None or not handle.accepted:
        print("SMOKE_D_CART=FAIL reason=goal_rejected")
        return 1
    result = handle.get_result_async()
    end = time.time() + 20
    while not result.done() and time.time() < end:
        node.spin_for(0.05)
    node.spin_for(1.0)
    final = node.joints.position[0]
    print(f"joint={name} target={target:.4f} final={final:.4f} delta={final - start:.4f}")
    ok = abs(final - target) <= 0.02
    print(f"SMOKE_D_CART={'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def main() -> int:
    mode = sys.argv[1]
    rclpy.init()
    node = Probe(mode)
    try:
        if mode == "diff_drive":
            return run_diff_drive(node, speed=0.3, duration=2.0)
        return run_cart(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    sys.exit(main())
