"""Spike item 3/4: parallel gripper on an isolated rig.

Item 3: open/close through a ROS 2 action interface (FollowJointTrajectory).
Item 4: five grasp trials (close, lift 5 cm, hold 10 s, measure slip).

Each trial spawns a fresh 45 mm / 80 g cube between the open fingers (the
roadmap allows placing the cube between open fingers for this isolated test).
The rig follows the Robotiq 2F-85 kinematic pattern (two parallel fingers,
one mimic joint) on a prismatic lift; the arm is not involved.
"""

from __future__ import annotations

import json
import re
import subprocess
import time
from pathlib import Path

import rclpy
from control_msgs.action import FollowJointTrajectory
from rclpy.action import ActionClient
from rclpy.node import Node
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

ROOT = Path(__file__).resolve().parents[1]
CUBE_SDF = ROOT / "simulation" / "gripper_rig" / "cube.sdf"
CUBE_INITIAL_Z = 0.0225
OPEN_POSITION = 0.0
CLOSED_POSITION = 0.0048
LIFT_HEIGHT = 0.05
HOLD_SECONDS = 10.0

POSE_RE = re.compile(r"\[(-?\d+\.\d+) (-?\d+\.\d+) (-?\d+\.\d+)\]")


def gz(*args: str) -> str:
    return subprocess.run(
        ["gz", *args], check=True, capture_output=True, text=True, timeout=5
    ).stdout


def cube_z() -> float:
    out = gz("model", "-m", "cube", "-p")
    match = POSE_RE.search(out)
    if not match:
        raise RuntimeError(f"cannot parse cube pose from: {out!r}")
    return float(match.group(3))


def remove_cube() -> None:
    subprocess.run(
        [
            "gz",
            "service",
            "-s",
            "/world/gripper_rig/remove",
            "--reqtype",
            "gz.msgs.Entity",
            "--reptype",
            "gz.msgs.Boolean",
            "--timeout",
            "2000",
            "--req",
            'name: "cube", type: 2',
        ],
        capture_output=True,
        text=True,
        timeout=5,
    )


def create_cube() -> None:
    subprocess.run(
        [
            "ros2",
            "run",
            "ros_gz_sim",
            "create",
            "-world",
            "gripper_rig",
            "-name",
            "cube",
            "-file",
            str(CUBE_SDF),
            "-x",
            "0",
            "-y",
            "0",
            "-z",
            str(CUBE_INITIAL_Z),
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=15,
    )


class Spike(Node):
    def __init__(self) -> None:
        super().__init__("spike_gripper_grasp")
        self.latest: dict[str, float] = {}
        self.create_subscription(JointState, "/joint_states", self.on_joint_state, 10)
        self.lift_client = ActionClient(
            self, FollowJointTrajectory, "/lift_controller/follow_joint_trajectory"
        )
        self.gripper_client = ActionClient(
            self, FollowJointTrajectory, "/gripper_controller/follow_joint_trajectory"
        )

    def on_joint_state(self, msg: JointState) -> None:
        self.latest = dict(zip(msg.name, msg.position))

    def spin_for(self, seconds: float) -> None:
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.05)

    def wait_until(self, joint: str, predicate, timeout: float = 3.0) -> bool:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            rclpy.spin_once(self, timeout_sec=0.05)
            if predicate(self.latest.get(joint, float("nan"))):
                return True
        return False

    def send_trajectory(
        self,
        client: ActionClient,
        joint: str,
        target: float,
        seconds: float = 1.0,
        timeout: float = 6.0,
    ) -> dict:
        if not client.wait_for_server(timeout_sec=5.0):
            return {"accepted": False, "error": "action server unavailable"}
        goal = FollowJointTrajectory.Goal()
        trajectory = JointTrajectory()
        trajectory.joint_names = [joint]
        point = JointTrajectoryPoint()
        point.positions = [target]
        point.time_from_start.sec = int(seconds)
        point.time_from_start.nanosec = int((seconds % 1.0) * 1e9)
        trajectory.points = [point]
        goal.trajectory = trajectory

        handle = None
        for _ in range(2):
            send_future = client.send_goal_async(goal)
            rclpy.spin_until_future_complete(self, send_future, timeout_sec=5.0)
            handle = send_future.result()
            if handle is not None:
                break
        if handle is None or not handle.accepted:
            return {"accepted": False, "error": "goal rejected or no response"}

        result_future = handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future, timeout_sec=timeout)
        if not result_future.done():
            return {"accepted": True, "error": "no result"}
        result = result_future.result().result
        return {
            "accepted": True,
            "error_code": int(result.error_code),
            "error_string": result.error_string,
        }

    def lift(self, target: float) -> dict:
        info = self.send_trajectory(self.lift_client, "lift_joint", target, seconds=1.0)
        self.spin_for(0.8)
        return info

    def gripper(self, target: float) -> dict:
        info = self.send_trajectory(
            self.gripper_client, "right_finger_joint", target, seconds=1.0
        )
        self.spin_for(0.8)
        return info


def main() -> int:
    rclpy.init()
    node = Spike()
    node.spin_for(1.0)

    # Item 3: open/close through the action interface, with no cube present.
    remove_cube()
    node.lift(0.0)
    node.spin_for(0.5)

    item3 = []
    for target in (CLOSED_POSITION, OPEN_POSITION, CLOSED_POSITION, OPEN_POSITION):
        result = node.gripper(target)
        node.spin_for(0.4)
        positions = {
            "right": round(node.latest.get("right_finger_joint", float("nan")), 5),
            "left": round(node.latest.get("left_finger_joint", float("nan")), 5),
        }
        item3.append({"command": target, "result": result, "joints": positions})
        print(f"item3 command={target}: {positions} result={result}")

    open_ok = item3[1]["joints"]["right"] <= 0.001 and item3[3]["joints"]["right"] <= 0.001
    close_ok = item3[0]["joints"]["right"] >= 0.0045 and item3[2]["joints"]["right"] >= 0.0045
    item3_pass = open_ok and close_ok and all(t["result"].get("accepted") for t in item3)

    # Item 4: five grasp trials with a fresh cube each time.
    trials = []
    for index in range(1, 6):
        node.lift(0.0)
        node.gripper(OPEN_POSITION)
        node.wait_until("right_finger_joint", lambda x: x <= 0.001)
        remove_cube()
        create_cube()
        node.spin_for(1.5)

        z_start = cube_z()
        close_result = node.gripper(CLOSED_POSITION)
        node.wait_until("right_finger_joint", lambda x: x >= 0.0040, timeout=2.0)
        finger_after_close = round(node.latest.get("right_finger_joint", float("nan")), 5)
        z_closed = cube_z()

        lift_result = node.lift(LIFT_HEIGHT)
        z_lifted = cube_z()

        samples = []
        for _ in range(5):
            node.spin_for(HOLD_SECONDS / 5.0)
            samples.append(round(cube_z(), 5))
        z_after_hold = samples[-1]

        lift_height = z_lifted - z_start
        hold_slip = z_after_hold - z_lifted
        success = (
            lift_height > 0.030
            and abs(hold_slip) < 0.005
            and abs(z_closed - z_start) < 0.010
        )

        trial = {
            "trial": index,
            "z_start": round(z_start, 5),
            "z_closed": round(z_closed, 5),
            "finger_after_close": finger_after_close,
            "z_lifted": round(z_lifted, 5),
            "samples_during_hold": samples,
            "lift_height": round(lift_height, 5),
            "hold_slip": round(hold_slip, 5),
            "success": success,
            "close_result": close_result,
            "lift_result": lift_result,
        }
        trials.append(trial)
        print(
            f"trial {index}: start={z_start:.4f} closed={z_closed:.4f} "
            f"lifted={z_lifted:.4f} lift={lift_height:.4f} "
            f"slip={hold_slip:+.4f} finger={finger_after_close} success={success}"
        )

        node.gripper(OPEN_POSITION)
        node.lift(0.0)
        remove_cube()

    passed = sum(t["success"] for t in trials)
    summary = {
        "rig": "isolated parallel gripper, Robotiq 2F-85 kinematic pattern, prismatic lift",
        "note": "fresh cube spawned between open fingers each trial; no arm involved",
        "open_position_m": OPEN_POSITION,
        "close_position_m": CLOSED_POSITION,
        "lift_height_m": LIFT_HEIGHT,
        "hold_seconds": HOLD_SECONDS,
        "item3_action_interface": item3,
        "item3_pass": item3_pass,
        "trials": trials,
        "passed_trials": passed,
        "verdict": "PASS" if item3_pass and passed == 5 else "FAIL",
    }

    out_dir = ROOT / "docs" / "gates" / "phase-0"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "spike_gripper.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(
        f"RESULT={summary['verdict']} item3={'PASS' if item3_pass else 'FAIL'} "
        f"grasps={passed}/5"
    )

    node.destroy_node()
    rclpy.shutdown()
    return 0 if summary["verdict"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
