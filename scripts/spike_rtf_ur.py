"""Measure Gazebo real-time factor on the UR5e simulation, headless."""

from __future__ import annotations

import time

import rclpy
from rclpy.node import Node
from rosgraph_msgs.msg import Clock


class Rtf(Node):
    def __init__(self) -> None:
        super().__init__("spike_rtf_ur")
        self.latest = None
        self.create_subscription(Clock, "/clock", self.on_clock, 10)

    def on_clock(self, msg: Clock) -> None:
        self.latest = msg.clock.sec + msg.clock.nanosec * 1e-9

    def spin_for(self, seconds: float) -> None:
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.05)


def main() -> int:
    rclpy.init()
    node = Rtf()
    node.spin_for(5.0)
    if node.latest is None:
        print("FAIL: no /clock samples")
        return 1
    sim0 = node.latest
    wall0 = time.monotonic()
    node.spin_for(120.0)
    wall = time.monotonic() - wall0
    sim = node.latest - sim0
    rtf = sim / wall
    print(f"UR_RTF rtf={rtf:.3f} sim_s={sim:.1f} wall_s={wall:.1f}")
    node.destroy_node()
    rclpy.shutdown()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
