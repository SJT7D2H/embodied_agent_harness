#!/usr/bin/env python3
"""Phase 0 · 0.8 reset check — 10 consecutive world resets, every pose verified.

Reset goes through the simulator-control service (`ros_gz_interfaces/srv/ControlWorld`, bridged to
`/world/phase0_reset_world/control`). Poses are read with `gz model -m <name> -p`, so the check does
not depend on the pose bridge, and they are compared against `config/scene_registry.yaml` — the
contract — not against the first observation.
"""

from __future__ import annotations

import math
import re
import subprocess
import sys
import time

import rclpy
import yaml
from rclpy.node import Node
from ros_gz_interfaces.msg import WorldControl
from ros_gz_interfaces.srv import ControlWorld

ATTEMPTS = 10
REGISTRY = "/home/sjt/embodied_agent_harness/config/scene_registry.yaml"
POSE_RE = re.compile(
    r"- Name: (?P<name>\w+).*?"
    r"\[(?P<x>-?\d+\.\d+) (?P<y>-?\d+\.\d+) (?P<z>-?\d+\.\d+)\].*?"
    r"\[(?P<rr>-?\d+\.\d+) (?P<p>-?\d+\.\d+) (?P<yaw>-?\d+\.\d+)\]",
    re.S,
)


def load_registry() -> tuple[dict[str, tuple[float, float, float, float]], float, float]:
    with open(REGISTRY) as fh:
        text = fh.read()
    block = text.split("```yaml", 1)[1].split("```", 1)[0]
    reg = yaml.safe_load(block)
    expected: dict[str, tuple[float, float, float, float]] = {}
    for key, pose_key in (("objects", "initial_pose"), ("tables", "pose"), ("trays", "pose")):
        for entry in reg.get(key, []):
            pose = entry[pose_key]
            expected[entry["id"]] = (
                float(pose["x"]),
                float(pose["y"]),
                float(pose["z"]),
                float(pose.get("yaw", 0.0)),
            )
    tol = reg["tolerances"]["reset"]
    return expected, float(tol["position_m"]), float(tol["yaw_rad"])


def read_pose(name: str) -> tuple[float, float, float, float] | None:
    out = subprocess.run(
        ["gz", "model", "-m", name, "-p"], capture_output=True, text=True, timeout=20
    )
    match = POSE_RE.search(out.stdout)
    if not match:
        return None
    return (float(match["x"]), float(match["y"]), float(match["z"]), float(match["yaw"]))


class ResetClient(Node):
    def __init__(self) -> None:
        super().__init__("reset_check")
        self.client = self.create_client(ControlWorld, "/world/phase0_reset_world/control")

    def reset(self) -> bool:
        req = ControlWorld.Request()
        wc = WorldControl()
        wc.reset.all = True
        req.world_control = wc
        fut = self.client.call_async(req)
        end = time.time() + 10
        while not fut.done() and time.time() < end:
            rclpy.spin_once(self, timeout_sec=0.02)
        return fut.done() and bool(fut.result().success)


def main() -> int:
    expected, pos_tol, yaw_tol = load_registry()
    rclpy.init()
    node = ResetClient()
    if not node.client.wait_for_service(timeout_sec=30.0):
        print("RESET_CHECK=FAIL reason=no_control_service")
        return 1

    failures = 0
    for attempt in range(1, ATTEMPTS + 1):
        ok_rpc = node.reset()
        time.sleep(0.4)
        worst_pos = 0.0
        worst_yaw = 0.0
        bad: list[str] = []
        for name, exp in expected.items():
            got = read_pose(name)
            if got is None:
                bad.append(f"{name}:unreadable")
                continue
            dpos = math.dist(exp[:3], got[:3])
            dyaw = abs(math.atan2(math.sin(exp[3] - got[3]), math.cos(exp[3] - got[3])))
            worst_pos = max(worst_pos, dpos)
            worst_yaw = max(worst_yaw, dyaw)
            if dpos > pos_tol or dyaw > yaw_tol:
                bad.append(f"{name}:dpos={dpos * 1000:.1f}mm,dyaw={dyaw:.4f}")
        passed = ok_rpc and not bad
        failures += 0 if passed else 1
        detail = ";".join(bad) if bad else "all inside tolerance"
        print(
            f"reset {attempt:2d}/{ATTEMPTS} rpc_ok={ok_rpc} worst_dpos={worst_pos * 1000:.1f}mm "
            f"worst_dyaw={worst_yaw:.4f}rad {detail} -> {'PASS' if passed else 'FAIL'}"
        )

    verdict = "PASS" if failures == 0 else "FAIL"
    print(f"RESET_CHECK={verdict} verified={ATTEMPTS - failures}/{ATTEMPTS}")
    node.destroy_node()
    rclpy.shutdown()
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
