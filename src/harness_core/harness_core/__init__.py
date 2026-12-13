"""Harness core: logic that must stay testable without ROS or a simulator.

Modules here never import rclpy. Everything that needs a node lives in the ROS
packages instead; that separation is what lets CI run the whole unit pyramid
without a simulator (04 §7.4).
"""
