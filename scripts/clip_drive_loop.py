#!/usr/bin/env python3
"""Phase 0 · drive the diff-drive base in a square loop, for the evidence clip."""

from __future__ import annotations

import sys
import time

import rclpy
from geometry_msgs.msg import TwistStamped
from rclpy.node import Node

LAPS = int(sys.argv[1]) if len(sys.argv) > 1 else 2


def main() -> None:
    rclpy.init()
    node = Node("clip_drive")
    pub = node.create_publisher(TwistStamped, "/diff_drive_base_controller/cmd_vel", 10)

    def drive(lin: float, ang: float, seconds: float) -> None:
        end = time.time() + seconds
        while time.time() < end:
            msg = TwistStamped()
            msg.header.stamp = node.get_clock().now().to_msg()
            msg.twist.linear.x = lin
            msg.twist.angular.z = ang
            pub.publish(msg)
            rclpy.spin_once(node, timeout_sec=0.05)

    time.sleep(2.0)
    for _ in range(LAPS):
        drive(0.4, 0.0, 3.0)
        drive(0.0, 0.0, 0.4)
        drive(0.0, 0.78, 2.0)
        drive(0.0, 0.0, 0.4)
    print("CLIP_DRIVE_DONE")
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
