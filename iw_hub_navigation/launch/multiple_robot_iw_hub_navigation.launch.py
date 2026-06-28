import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, GroupAction, IncludeLaunchDescription, LogInfo
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, TextSubstitution


def generate_launch_description():
    iw_hub_nav_dir = get_package_share_directory("iw_hub_navigation")
    nav2_bringup_dir = get_package_share_directory("nav2_bringup")
    nav2_bringup_launch_dir = os.path.join(nav2_bringup_dir, "launch")
    rviz_config_dir = os.path.join(iw_hub_nav_dir, "rviz2", "iw_hub_navigation.rviz")

    robots = [
        {"name": "robot1", "namespace": "iw_hub_ros"},
        {"name": "robot2", "namespace": "iw_hub_ros_01"},
    ]

    use_sim_time = LaunchConfiguration("use_sim_time", default="True")
    map_yaml_file = LaunchConfiguration("map")
    default_bt_xml_filename = LaunchConfiguration("default_bt_xml_filename")
    autostart = LaunchConfiguration("autostart")
    rviz_config_file = LaunchConfiguration("rviz_config")
    use_rviz = LaunchConfiguration("use_rviz")
    log_settings = LaunchConfiguration("log_settings", default="true")

    declare_map_yaml_cmd = DeclareLaunchArgument(
        "map",
        default_value=os.path.join(iw_hub_nav_dir, "maps", "iw_hub_warehouse_navigation.yaml"),
        description="Full path to map file to load",
    )
    declare_robot1_params_file_cmd = DeclareLaunchArgument(
        "robot1_params_file",
        default_value=os.path.join(iw_hub_nav_dir, "params", "multi_robot_iw_hub_navigation_params_1.yaml"),
        description="Full path to the ROS2 parameters file to use for robot1 launched nodes",
    )
    declare_robot2_params_file_cmd = DeclareLaunchArgument(
        "robot2_params_file",
        default_value=os.path.join(iw_hub_nav_dir, "params", "multi_robot_iw_hub_navigation_params_2.yaml"),
        description="Full path to the ROS2 parameters file to use for robot2 launched nodes",
    )
    declare_bt_xml_cmd = DeclareLaunchArgument(
        "default_bt_xml_filename",
        default_value=os.path.join(
            get_package_share_directory("nav2_bt_navigator"), "behavior_trees", "navigate_w_replanning_only_if_path_becomes_invalid.xml"
        ),
        description="Full path to the behavior tree xml file to use",
    )
    declare_autostart_cmd = DeclareLaunchArgument(
        "autostart", default_value="True", description="Automatically startup the stacks"
    )
    declare_rviz_config_file_cmd = DeclareLaunchArgument(
        "rviz_config", default_value=rviz_config_dir, description="Full path to the RVIZ config file to use."
    )
    declare_use_rviz_cmd = DeclareLaunchArgument("use_rviz", default_value="False", description="Whether to start RVIZ")

    nav_instances_cmds = []
    for robot in robots:
        params_file = LaunchConfiguration(robot["name"] + "_params_file")

        group = GroupAction(
            [
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(os.path.join(nav2_bringup_launch_dir, "rviz_launch.py")),
                    condition=IfCondition(use_rviz),
                    launch_arguments={
                        "namespace": TextSubstitution(text=robot["namespace"]),
                        "use_namespace": "True",
                        "rviz_config": rviz_config_file,
                    }.items(),
                ),
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        os.path.join(iw_hub_nav_dir, "launch", "iw_hub_navigation_individual.launch.py")
                    ),
                    launch_arguments={
                        "namespace": robot["namespace"],
                        "use_namespace": "True",
                        "map": map_yaml_file,
                        "use_sim_time": use_sim_time,
                        "params_file": params_file,
                        "default_bt_xml_filename": default_bt_xml_filename,
                        "autostart": autostart,
                    }.items(),
                ),
                LogInfo(condition=IfCondition(log_settings), msg=["Launching ", robot["namespace"]]),
                LogInfo(condition=IfCondition(log_settings), msg=[robot["namespace"], " map yaml: ", map_yaml_file]),
                LogInfo(condition=IfCondition(log_settings), msg=[robot["namespace"], " params yaml: ", params_file]),
            ]
        )
        nav_instances_cmds.append(group)

    ld = LaunchDescription()
    ld.add_action(declare_map_yaml_cmd)
    ld.add_action(declare_robot1_params_file_cmd)
    ld.add_action(declare_robot2_params_file_cmd)
    ld.add_action(declare_bt_xml_cmd)
    ld.add_action(declare_use_rviz_cmd)
    ld.add_action(declare_autostart_cmd)
    ld.add_action(declare_rviz_config_file_cmd)
    for nav_instance_cmd in nav_instances_cmds:
        ld.add_action(nav_instance_cmd)
    return ld
