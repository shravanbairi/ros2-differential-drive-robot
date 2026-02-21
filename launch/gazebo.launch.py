#!/usr/bin/env python3
"""
Gazebo Launch File for Robot Simulation

This launch file:
1. Starts Gazebo with an empty world
2. Spawns the robot from URDF
3. Starts robot_state_publisher for TF
4. Publishes robot description

Usage:
    ros2 launch my_robot_simulation gazebo.launch.py
"""

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, Command
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    
    # Get package directories
    pkg_share = get_package_share_directory('my_robot_simulation')
    gazebo_ros_share = get_package_share_directory('gazebo_ros')
    
    # Paths
    urdf_file = os.path.join(pkg_share, 'urdf', 'my_robot.urdf')
    world_file = os.path.join(pkg_share, 'worlds', 'empty.world')
    
    # Launch arguments
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    
    # Read URDF
    robot_description = ParameterValue(
        Command(['cat ', urdf_file]),
        value_type=str
    )
    
    # ========== GAZEBO SERVER ==========
    # Starts the physics simulation (headless)
    gzserver = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_share, 'launch', 'gzserver.launch.py')
        ),
        launch_arguments={'world': world_file}.items()
    )
    
    # ========== GAZEBO CLIENT ==========
    # Starts the GUI visualization
    gzclient = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_share, 'launch', 'gzclient.launch.py')
        )
    )
    
    # ========== ROBOT STATE PUBLISHER ==========
    # Publishes TF transforms based on URDF
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': use_sim_time
        }]
    )
    
    # ========== SPAWN ROBOT IN GAZEBO ==========
    # Places the robot in the Gazebo world
    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_robot',
        output='screen',
        arguments=[
            '-entity', 'my_robot',
            '-topic', 'robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.2',  # Spawn slightly above ground
        ]
    )
    
    # Launch everything
    return LaunchDescription([
        gzserver,
        gzclient,
        robot_state_publisher,
        spawn_robot
    ])
