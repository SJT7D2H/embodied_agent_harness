from pathlib import Path

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

ROOT = Path(__file__).resolve().parents[2]


def generate_launch_description() -> LaunchDescription:
    world = str(ROOT / "simulation" / "worlds" / "gripper_rig.sdf")
    urdf = str(ROOT / "simulation" / "gripper_rig" / "gripper_rig.urdf")
    controllers = str(ROOT / "config" / "gripper_rig_controllers.yaml")

    robot_description = {
        "robot_description": Command(
            [FindExecutable(name="xacro"), " ", urdf, " controllers_yaml:=", controllers]
        )
    }

    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            [PathJoinSubstitution([FindPackageShare("ros_gz_sim"), "launch", "gz_sim.launch.py"])]
        ),
        launch_arguments=[("gz_args", f"-r -v 1 -s {world}")],
    )

    rsp = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="screen",
        parameters=[robot_description, {"use_sim_time": True}],
    )

    spawn = Node(
        package="ros_gz_sim",
        executable="create",
        output="screen",
        arguments=[
            "-topic",
            "robot_description",
            "-name",
            "gripper_rig",
            "-allow_renaming",
            "true",
        ],
    )

    jsb = Node(
        package="controller_manager", executable="spawner", arguments=["joint_state_broadcaster"]
    )
    lift = Node(package="controller_manager", executable="spawner", arguments=["lift_controller"])
    gripper = Node(
        package="controller_manager", executable="spawner", arguments=["gripper_controller"]
    )

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=["/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock"],
        output="screen",
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("use_sim_time", default_value="true"),
            gz_sim,
            bridge,
            rsp,
            spawn,
            RegisterEventHandler(OnProcessExit(target_action=spawn, on_exit=[jsb])),
            RegisterEventHandler(OnProcessExit(target_action=jsb, on_exit=[lift])),
            RegisterEventHandler(OnProcessExit(target_action=lift, on_exit=[gripper])),
        ]
    )
