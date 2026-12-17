import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # 1. 获取各个路径
    pkg_share = get_package_share_directory('my_chassis_pkg')
    nav2_bringup_dir = get_package_share_directory('nav2_bringup')
    
    # 地图文件路径
    map_file = os.path.join(pkg_share, 'maps', 'my_map.yaml')
    
    # 参数文件路径 (这里先定义好变量)
    params_file = os.path.join(pkg_share, 'config', 'nav2_params.yaml')

    # 2. 启动 Nav2 核心
    nav2_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            os.path.join(nav2_bringup_dir, 'launch', 'bringup_launch.py')
        ]),
        launch_arguments={
            'map': map_file,
            'use_sim_time': 'true',
            'params_file': params_file, 
            'autostart': 'true'
        }.items()
    )

    # 3. 启动 Rviz2
    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', os.path.join(nav2_bringup_dir, 'rviz', 'nav2_default_view.rviz')],
        parameters=[{'use_sim_time': True}]
    )

    return LaunchDescription([
        nav2_launch,
        rviz_node
    ])

