#!/usr/bin/env python3
"""Phase 0 · smoke e — Nav2 loopback demo: one NavigateToPose goal through the bt_navigator action.

Plain rclpy action client on purpose: BasicNavigator insists on an AMCL localizer, which the
loopback demo does not start (it fakes perfect TF instead).
"""

from __future__ import annotations

import sys
import time

import rclpy
from nav2_msgs.action import NavigateToPose
from rclpy.action import ActionClient
from rclpy.node import Node


def main() -> int:
    rclpy.init()
    node = Node("smoke_e_client")
    client = ActionClient(node, NavigateToPose, "/navigate_to_pose")
    t0 = time.time()

    if not client.wait_for_server(timeout_sec=60.0):
        print("SMOKE_E=FAIL reason=no_navigate_to_pose_action_server")
        return 1

    goal = NavigateToPose.Goal()
    goal.pose.header.frame_id = "map"
    goal.pose.header.stamp = node.get_clock().now().to_msg()
    goal.pose.pose.position.x = 1.0
    goal.pose.pose.position.y = 0.0
    goal.pose.pose.orientation.w = 1.0

    feedbacks = []

    def on_feedback(msg) -> None:  # noqa: ANN001
        feedbacks.append(msg.feedback.distance_remaining)

    send = client.send_goal_async(goal, feedback_callback=on_feedback)
    end = time.time() + 20
    while not send.done() and time.time() < end:
        rclpy.spin_once(node, timeout_sec=0.05)
    handle = send.result()
    if handle is None or not handle.accepted:
        print("SMOKE_E=FAIL reason=goal_rejected")
        return 1
    print("goal accepted")

    result_future = handle.get_result_async()
    end = time.time() + 180
    while not result_future.done() and time.time() < end:
        rclpy.spin_once(node, timeout_sec=0.05)

    status = result_future.result().status if result_future.done() else None
    elapsed = time.time() - t0
    if feedbacks:
        print(f"feedback_n={len(feedbacks)} first={feedbacks[0]:.3f} last={feedbacks[-1]:.3f}")
    print(f"status={status} (4 == STATUS_SUCCEEDED)")
    print(f"SMOKE_E_ELAPSED_S={elapsed:.1f}")
    ok = status == 4
    print(f"SMOKE_E={'PASS' if ok else 'FAIL'}")
    node.destroy_node()
    rclpy.shutdown()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
