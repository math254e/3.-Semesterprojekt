from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    bringup = Path(get_package_share_directory('turtlebot3_bringup'))
    return LaunchDescription([
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(bringup / 'launch' / 'robot.launch.py'))
        ),
        Node(package='rb3_package', executable='rb3_node', output='screen', additional_env={'PYTHONUNBUFFERED': '1'}), 
        
    ])
