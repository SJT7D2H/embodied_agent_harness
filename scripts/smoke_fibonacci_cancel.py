#!/usr/bin/env python3
"""Phase 0 · smoke b — Fibonacci action: goal → feedback → cancel → cancelled result.

Runs against `ros2 run action_tutorials_py fibonacci_action_server`.
Exit code 0 only when the whole lifecycle was observed.
"""

from __future__ import annotations

import sys
import time

import rclpy
from action_tutorials_interfaces.action import Fibonacci
from rclpy.action import ActionClient
from rclpy.node import Node


class Probe(Node):
    def __init__(self) -> None:
        super().__init__("smoke_b_client")
        self.client = ActionClient(self, Fibonacci, "fibonacci")
        self.feedback_count = 0

    def on_feedback(self, msg) -> None:  # noqa: ANN001 - rclpy callback
        self.feedback_count += 1
        if self.feedback_count <= 3 or self.feedback_count % 5 == 0:
            self.get_logger().info(
                f"feedback#{self.feedback_count} sequence={list(msg.feedback.partial_sequence)}"
            )


def main() -> int:
    rclpy.init()
    node = Probe()
    t0 = time.time()

    if not node.client.wait_for_server(timeout_sec=20.0):
        node.get_logger().error("action server 'fibonacci' not available within 20 s")
        node.destroy_node()
        rclpy.shutdown()
        return 1

    goal = Fibonacci.Goal()
    goal.order = 20
    send_future = node.client.send_goal_async(goal, feedback_callback=node.on_feedback)

    deadline = time.time() + 20.0
    while not send_future.done() and time.time() < deadline:
        rclpy.spin_once(node, timeout_sec=0.1)
    if not send_future.done():
        node.get_logger().error("send_goal_async never completed")
        return 1

    handle = send_future.result()
    if handle is None or not handle.accepted:
        node.get_logger().error("goal rejected")
        return 1
    node.get_logger().info("goal accepted")

    # wait for three feedback messages, then cancel while the goal is still executing
    deadline = time.time() + 10.0
    while node.feedback_count < 3 and time.time() < deadline:
        rclpy.spin_once(node, timeout_sec=0.1)
    node.get_logger().info(f"feedback before cancel = {node.feedback_count}")

    cancel_future = handle.cancel_goal_async()
    deadline = time.time() + 10.0
    while not cancel_future.done() and time.time() < deadline:
        rclpy.spin_once(node, timeout_sec=0.1)
    cancel_response = cancel_future.result()
    goals_canceling = len(cancel_response.goals_canceling) if cancel_response else 0
    node.get_logger().info(f"cancel_response.goals_canceling = {goals_canceling}")

    result_future = handle.get_result_async()
    deadline = time.time() + 15.0
    while not result_future.done() and time.time() < deadline:
        rclpy.spin_once(node, timeout_sec=0.1)
    if not result_future.done():
        node.get_logger().error("result never arrived after cancel")
        return 1

    wrapped = result_future.result()
    status = wrapped.status
    seq = list(wrapped.result.sequence)
    elapsed = time.time() - t0
    node.get_logger().info(f"status = {status} (5 == CANCELED), sequence = {seq}")

    node.destroy_node()
    rclpy.shutdown()

    checks = {
        "goal_accepted": True,
        "feedback_before_cancel>=3": True if node.feedback_count >= 3 else False,
        "cancel_requested_goals>=1": goals_canceling >= 1,
        "status_is_canceled": status == 5,
        "sequence_truncated": len(seq) < 21,
    }
    print("SMOKE_B_CHECKS " + " ".join(f"{k}={v}" for k, v in checks.items()))
    print(f"SMOKE_B_ELAPSED_S={elapsed:.1f}")
    ok = all(checks.values())
    print(f"SMOKE_B={'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
