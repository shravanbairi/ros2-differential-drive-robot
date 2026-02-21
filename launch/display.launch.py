#!/usr/bin/env python3
"""
RViz Launch File for Robot Visualization

This launch file:
1. Publishes the robot description (URDF) to /robot_description topic
2. Starts robot_state_publisher to broadcast TF transforms
3. Starts joint_state_publisher_gui for manual joint control
4. Launches RViz2 with a custom configuration

Usage:
    ros2 launch my_robot_simulation display.launch.py
"""

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    
    # Get the package directory
    pkg_share = get_package_share_directory('my_robot_simulation')
    
    # Path to URDF file
    urdf_file = os.path.join(pkg_share, 'urdf', 'my_robot.urdf')
    
    # Path to RViz config file
    rviz_config_file = os.path.join(pkg_share, 'config', 'view_robot.rviz')
    
    # Declare launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time')
    
    declare_use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation (Gazebo) clock if true'
    )
    
    # Read the URDF file
    # We use Command to allow for xacro processing in the future
    robot_description_content = Command(['cat ', urdf_file])
    robot_description = {'robot_description': ParameterValue(robot_description_content, value_type=str)}
    
    # Robot State Publisher Node
    # This node publishes the robot's state (TF transforms) based on URDF and joint states
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[
            robot_description,
            {'use_sim_time': use_sim_time}
        ]
    )
    
    # Joint State Publisher GUI Node
    # This provides a GUI to manually control joint positions
    # Very useful for testing - you can move the wheels and see them rotate!
    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}]
    )
    
    # RViz2 Node
    # Launches RViz with our custom configuration
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_config_file],
        parameters=[{'use_sim_time': use_sim_time}]
    )
    
    # Create and return the launch description
    return LaunchDescription([
        declare_use_sim_time_arg,
        robot_state_publisher_node,
        joint_state_publisher_gui_node,
        rviz_node
    ])
