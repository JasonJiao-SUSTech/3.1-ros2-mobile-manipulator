# ROS 2 移动机械臂仿真系统 / Mobile Manipulator Simulation

南方科技大学大三上 **ME332 机器人操作系统（Robot Operating System）** 期末项目。基于 **ROS 2 Humble** 与 **Gazebo** 构建差速底盘 + 四自由度机械臂 + 夹爪的移动操作机器人仿真系统，完整集成 `ros2_control`、Nav2 自主导航、MoveIt 2 运动规划与抓取，以及手势/语音人机交互模块。

> **English Overview**  
> A ROS 2 Humble mobile manipulator simulation — final project for **ME332 Robot Operating System** at SUSTech (Year 3, Semester 1). It models a differential-drive chassis with a 4-DOF arm and gripper in Gazebo, integrating `ros2_control`, Nav2 autonomous navigation, MoveIt 2 motion planning/grasping, and MediaPipe gesture + voice control.

## 核心功能 / Features

- **机器人建模（Robot Model）**：使用 URDF/Xacro 描述差速移动底盘、4 自由度机械臂与末端夹爪
- **仿真与控制（Simulation & Control）**：Gazebo 仿真环境，搭配 `ros2_control` 差速驱动控制器与关节轨迹控制器
- **自主导航（Navigation）**：Nav2 参数配置、AMCL 定位、自建地图（`my_map`）、课程地图（`teacher_map`）与在线建图
- **运动规划与抓取（Manipulation）**：MoveIt 2 配置、搬运任务流程（`carry_mission.py`）与抓取节点
- **人机交互（HRI）**：基于 MediaPipe 的手势识别控制节点与语音识别控制节点

## 目录结构 / Repository Structure

```text
Y3S1_Robot-Operating-System/
├── ros2_ws/src/my_chassis_pkg/  # ROS 2 核心功能包（URDF、Launch、配置、地图、世界、脚本、RViz）
├── media/                       # 演示视频（语音/手势识别、抓取、自建图与课程地图导航）
└── docs/                        # 期末报告、展示 PPT、开题文档与实验报告
```

### 功能包说明（`my_chassis_pkg`）

| 模块 / Component | 对应文件 / Files |
| --- | --- |
| 机器人模型 | `urdf/my_robot.urdf.xacro` |
| Gazebo 仿真 | `launch/gazebo.launch.py`, `worlds/` |
| Nav2 导航与建图 | `launch/navigation.launch.py`, `launch/online_mapping.launch.py`, `config/nav2_params.yaml`, `maps/` |
| MoveIt 2 与抓取 | `launch/move_group.launch.py`, `launch/carry_mission.py`, `scripts/simple_grasping.cpp`, `config/moveit_controllers.yaml` |
| 遥操作与自主任务 | `scripts/manual_control.py`, `scripts/autonomous_nav.py` |
| 语音与手势交互 | `scripts/gesture_control.py`, `scripts/voice_control.py` |

## 构建与运行 / Build & Run

环境要求：**ROS 2 Humble**（已安装 Gazebo、Nav2、MoveIt 2 及 `ros2_control`）。

```bash
cd ros2_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch my_chassis_pkg gazebo.launch.py
```

其他常用启动入口：

```bash
ros2 launch my_chassis_pkg navigation.launch.py
ros2 launch my_chassis_pkg move_group.launch.py
ros2 launch my_chassis_pkg online_mapping.launch.py
```

`build/`、`install/`、`log/` 等编译产物已通过 `.gitignore` 忽略。

## 文档索引 / Documentation

- `docs/final-report.pdf` — 完整期末项目报告
- `docs/presentation.pptx` — 项目答辩展示幻灯片
- `docs/project-proposal.pdf` — 课程项目要求与提案
- `docs/lab-reports/` — 各次实验报告
