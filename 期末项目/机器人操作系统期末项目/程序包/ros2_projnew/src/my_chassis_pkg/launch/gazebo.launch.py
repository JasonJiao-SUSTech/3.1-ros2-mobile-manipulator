import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import xacro

def generate_launch_description():
    pkg_name = 'my_chassis_pkg'
    
    # 获取相关路径
    pkg_share = get_package_share_directory(pkg_name)
    world_file = os.path.join(pkg_share, 'worlds', 'my_map.world')
    xacro_file = os.path.join(pkg_share, 'urdf', 'my_robot.urdf.xacro')

    # 解析 URDF
    robot_description_raw = xacro.process_file(xacro_file).toxml()

    # 1. 启动 Gazebo 服务端 (加载世界文件)
    start_gazebo_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gzserver.launch.py')
        ),
        launch_arguments={'world': world_file}.items()
    )

    # 2. 启动 Gazebo 客户端 (UI 界面)
    start_gazebo_client = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('gazebo_ros'), 'launch', 'gzclient.launch.py')
        )
    )

    # 3. 发布机器人状态 (Robot State Publisher)
    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[{'robot_description': robot_description_raw, 'use_sim_time': True}]
    )

    # 4. 在 Gazebo 中生成机器人
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description',
                   '-entity', 'my_robot',
                   '-x', '0.0', '-y', '0.0', 
                   '-z', '0.15'], # <--- 修改这里，改大一点，让它掉下来而不是卡住
        output='screen'
    )

    return LaunchDescription([
        start_gazebo_server,
        start_gazebo_client,
        node_robot_state_publisher,
        spawn_entity
    ])

