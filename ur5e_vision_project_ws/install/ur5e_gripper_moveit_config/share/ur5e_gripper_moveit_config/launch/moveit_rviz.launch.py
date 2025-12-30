import os
from launch import LaunchDescription
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import yaml

def load_yaml(package_name, file_path):
    package_path = get_package_share_directory(package_name)
    absolute_file_path = os.path.join(package_path, file_path)
    try:
        with open(absolute_file_path, 'r') as file:
            return yaml.safe_load(file)
    except OSError: return None

def generate_launch_description():
    # 1. 核心路径定义
    description_pkg = "Universal_Robots_ROS2_Description"
    moveit_config_pkg = "ur5e_gripper_moveit_config"
    
    # 指向你之前那个“扁平化”后的合理 URDF
    urdf_path = os.path.expanduser("~/ur5e_vision_project/ur5e_vision_project_ws/src/Universal_Robots_ROS2_Description/urdf/my_robot_temp.urdf")
    with open(urdf_path, 'r') as f:
        robot_description_config = {"robot_description": f.read()}

    # 2. 加载 SRDF (语义)
    srdf_path = os.path.join(get_package_share_directory(moveit_config_pkg), "config", "ur.srdf")
    with open(srdf_path, 'r') as f:
        robot_description_semantic_config = {"robot_description_semantic": f.read()}

    # 3. 加载 YAML 配置
    kinematics_yaml = load_yaml(moveit_config_pkg, "config/kinematics.yaml")
    ompl_planning_yaml = load_yaml(moveit_config_pkg, "config/ompl_planning.yaml")
    controllers_yaml = load_yaml(moveit_config_pkg, "config/moveit_controllers.yaml")

    # 4. 启动 move_group 节点
    move_group_node = Node(
        package="moveit_ros_move_group",
        executable="move_group",
        output="screen",
        parameters=[
            robot_description_config,
            robot_description_semantic_config,
            kinematics_yaml,
            ompl_planning_yaml,
            controllers_yaml,
            {"use_sim_time": True},
        ],
    )

    # 5. 启动集成的 RViz2 节点 (带 MoveIt 插件支持)
    rviz_config_file = os.path.join(get_package_share_directory(moveit_config_pkg), "config", "moveit.rviz")
    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="log",
        arguments=["-d", rviz_config_file],
        parameters=[
            robot_description_config,
            robot_description_semantic_config,
            kinematics_yaml,
            ompl_planning_yaml,
            {"use_sim_time": True},
        ],
    )

    return LaunchDescription([move_group_node, rviz_node])