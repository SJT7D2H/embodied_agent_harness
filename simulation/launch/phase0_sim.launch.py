"""Phase 0 · launch the reset world headless with the two bridges the reset check needs.

Run: ros2 launch <this file>  (or ros2 launch .../phase0_sim.launch.py world:=...)

Bridges:
  /world/phase0_reset_world/pose/info -> tf2_msgs/TFMessage   (pose readout)
  /world/phase0_reset_world/control   -> ros_gz_interfaces/srv/ControlWorld (reset)
  /clock                              -> rosgraph_msgs/Clock
"""

import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

WORLD = "phase0_reset_world"


def generate_launch_description() -> LaunchDescription:
    default_world = os.path.join(
        os.path.expanduser("~"),
        "embodied_agent_harness",
        "simulation",
        "worlds",
        f"{WORLD}.sdf",
    )
    world = LaunchConfiguration("world")

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [PathJoinSubstitution([FindPackageShare("ros_gz_sim"), "launch", "gz_sim.launch.py"])]
        ),
        launch_arguments={
            "gz_args": ["-r -s ", world],
            "on_exit_shutdown": "true",
        }.items(),
    )

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=[
            f"/world/{WORLD}/pose/info@tf2_msgs/msg/TFMessage",
            f"/world/{WORLD}/control@ros_gz_interfaces/srv/ControlWorld",
            "/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock",
        ],
        output="screen",
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("world", default_value=default_world),
            gz_sim,
            bridge,
        ]
    )
