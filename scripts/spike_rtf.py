#!/usr/bin/env python3
"""Phase 0 · 0.5 spike item 5 — real-time factor of a headless scene.

RTF = simulated seconds advanced per wall second, measured from `/clock` (the gz clock bridged to
ROS). No physics work is done here; the number reflects the machine running this scene.
"""

from __future__ import annotations

import sys
import time

import rclpy
from rclpy.node import Node
from rosgraph_msgs.msg import Clock

DURATION_S = float(sys.argv[1]) if len(sys.argv) > 1 else 120.0


class Rtf(Node):
    def __init__(self) -> None:
        super().__init__("spike_rtf")
        self.first = None
        self.last = None
        self.create_subscription(Clock, "/clock", self.on_clock, 50)

    def on_clock(self, msg) -> None:  # noqa: ANN001
        stamp = msg.clock.sec + msg.clock.nanosec * 1e-9
        if self.first is None:
            self.first = stamp
        self.last = stamp


def main() -> int:
    rclpy.init()
    node = Rtf()
    wall0 = time.time()
    while node.first is None and time.time() - wall0 < 30:
        rclpy.spin_once(node, timeout_sec=0.05)
    if node.first is None:
        print("SPIKE_ITEM5=FAIL reason=no_clock")
        return 1
    wall0 = time.time()
    sim0 = node.first
    while time.time() - wall0 < DURATION_S:
        rclpy.spin_once(node, timeout_sec=0.05)
    wall = time.time() - wall0
    sim = node.last - sim0
    rtf = sim / wall
    print(f"rtf={rtf:.2f} sim_s={sim:.1f} wall_s={wall:.1f} duration_budget={DURATION_S:.0f}s")
    print(f"SPIKE_ITEM5_RTF={rtf:.2f}")
    node.destroy_node()
    rclpy.shutdown()
    return 0


if __name__ == "__main__":
    sys.exit(main())
