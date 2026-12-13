#!/usr/bin/env python3
"""Phase 0 · 0.5 spike item 1 — drive the diff-drive base 1 m forward, then turn 90°.

Commands go out as `TwistStamped` on `/diff_drive_base_controller/cmd_vel` (Jazzy's
diff_drive_controller uses stamped velocity); odometry comes back on
`/diff_drive_base_controller/odom`.
"""

from __future__ import annotations

import math
import sys
import time

import rclpy
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from rclpy.node import Node


def yaw_of(q) -> float:  # noqa: ANN001
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


class BaseSpike(Node):
    def __init__(self) -> None:
        super().__init__("spike_base")
        self.odom = None
        self.pub = self.create_publisher(TwistStamped, "/diff_drive_base_controller/cmd_vel", 10)
        self.create_subscription(Odometry, "/diff_drive_base_controller/odom", self.on_odom, 10)

    def on_odom(self, msg) -> None:  # noqa: ANN001
        self.odom = msg

    def spin_for(self, seconds: float) -> None:
        end = time.time() + seconds
        while time.time() < end:
            rclpy.spin_once(self, timeout_sec=0.02)

    def drive(self, lin: float, ang: float, seconds: float) -> None:
        end = time.time() + seconds
        while time.time() < end:
            msg = TwistStamped()
            msg.header.stamp = self.get_clock().now().to_msg()
            msg.twist.linear.x = lin
            msg.twist.angular.z = ang
            self.pub.publish(msg)
            self.spin_for(0.05)


def main() -> int:
    rclpy.init()
    node = BaseSpike()
    deadline = time.time() + 20
    while node.odom is None and time.time() < deadline:
        node.spin_for(0.1)
    if node.odom is None:
        print("SPIKE_ITEM1=FAIL reason=no_odom")
        return 1

    start = node.odom.pose.pose
    x0, y0, yaw0 = start.position.x, start.position.y, yaw_of(start.orientation)

    # 1 m forward: 0.5 m/s for 2.0 s (acceleration-limited controller, so allow 3% slack)
    node.drive(0.5, 0.0, 2.0)
    node.drive(0.0, 0.0, 0.5)
    mid = node.odom.pose.pose
    dx = math.hypot(mid.position.x - x0, mid.position.y - y0)
    print(
        f"drive: dx={dx:.3f} m (target 1.000), yaw_drift={yaw_of(mid.orientation) - yaw0:+.3f} rad"
    )

    # 90° turn: 1.5708 rad at 0.8 rad/s
    node.drive(0.0, 0.8, 1.963)
    node.drive(0.0, 0.0, 0.5)
    end = node.odom.pose.pose
    dyaw = yaw_of(end.orientation) - yaw_of(mid.orientation)
    print(f"turn: dyaw={dyaw:+.3f} rad (target +1.571)")

    ok_drive = abs(dx - 1.0) <= 0.05
    ok_turn = abs(dyaw - math.pi / 2) <= 0.10
    print(
        f"SPIKE_ITEM1={'PASS' if ok_drive and ok_turn else 'FAIL'} "
        f"(drive_error_m={dx - 1.0:+.3f}, turn_error_rad={dyaw - math.pi / 2:+.3f})"
    )
    node.destroy_node()
    rclpy.shutdown()
    return 0 if (ok_drive and ok_turn) else 1


if __name__ == "__main__":
    sys.exit(main())
