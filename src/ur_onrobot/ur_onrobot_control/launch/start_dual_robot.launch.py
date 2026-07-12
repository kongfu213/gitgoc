import os
from launch import LaunchDescription
from launch.substitutions import Command, FindExecutable, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # 1. Gọi thẳng file XACRO TỔNG (Chứa 2 con đứng cách nhau 1 mét)
    robot_description_content = Command(
        [
            PathJoinSubstitution([FindExecutable(name="xacro")]),
            " ",
            PathJoinSubstitution([FindPackageShare("ur_onrobot_description"), "urdf", "dual_ur_onrobot.urdf.xacro"]),
            " use_fake_hardware:=true" # Bật chế độ mô phỏng
        ]
    )
    robot_description = {"robot_description": robot_description_content}

    # 2. Gọi thẳng file YAML TỔNG (Chứa cấu hình Controller cho cả left và right)
    controllers_file = PathJoinSubstitution(
        [FindPackageShare("ur_onrobot_control"), "config", "ur_onrobot_controllers_dual.yaml"]
    )

    # 3. MỘT Node Pub TF chung cho cả 2 con
    robot_state_publisher_node = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        output="both",
        parameters=[robot_description],
    )

    # 4. MỘT Node Controller Manager chung quản lý cả 2 cánh tay
    control_node = Node(
        package="controller_manager",
        executable="ros2_control_node",
        parameters=[robot_description, controllers_file],
        output="both",
    )

    # 5. Bật các Spawner điều khiển các khớp (Khớp tổng, Tay trái, Tay phải)
    spawners = []
    controller_names = [
        "joint_state_broadcaster",
        "left_scaled_joint_trajectory_controller",
        "left_finger_width_trajectory_controller",
        "right_scaled_joint_trajectory_controller",
        "right_finger_width_trajectory_controller"
    ]
    
    for controller in controller_names:
        spawners.append(
            Node(
                package="controller_manager",
                executable="spawner",
                arguments=[controller, "-c", "/controller_manager"],
            )
        )

    # 6. Bật RViz
    rviz_config_file = PathJoinSubstitution(
        [FindPackageShare("ur_onrobot_description"), "rviz", "view_robot.rviz"]
    )
    rviz_node = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="log",
        arguments=["-d", rviz_config_file],
    )

    # Gom hết vào Launch
    nodes = [robot_state_publisher_node, control_node, rviz_node] + spawners
    return LaunchDescription(nodes)