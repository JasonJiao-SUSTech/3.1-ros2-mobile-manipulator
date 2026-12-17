# ROS 2 Mobile Manipulator Simulation

A ROS 2 Humble mobile manipulator simulation — final project for **ME332 Robot Operating System** at SUSTech (Year 3, Semester 1).

The project models a mobile manipulator (differential-drive chassis + 4-DOF arm + gripper) in Gazebo and integrates `ros2_control`, Nav2 autonomous navigation, MoveIt 2 motion planning and grasping, plus gesture and voice interaction.

## Features

- **Robot model** — URDF/Xacro description of the differential-drive base, 4-DOF arm and end effector
- **Simulation & control** — Gazebo worlds with `ros2_control` differential-drive and joint-trajectory controllers
- **Navigation** — Nav2 configuration, AMCL localization, custom maps (`my_map`, `teacher_map`) and online mapping
- **Manipulation** — MoveIt 2 configuration, carry mission and simple grasping scripts
- **Human–robot interaction** — MediaPipe-based gesture control and speech-based voice control nodes

## Repository Layout

| Path | Contents |
| --- | --- |
| `ros2_ws/src/my_chassis_pkg/` | ROS 2 package: URDF, launch files, configuration, maps, worlds, scripts, rviz |
| `media/` | Demo videos: voice/gesture recognition, grasping, teacher map and own map |
| `docs/` | Final report, presentation, project proposal and lab reports |

### Package overview (`my_chassis_pkg`)

| Component | Files |
| --- | --- |
| Robot description | `urdf/my_robot.urdf.xacro` |
| Gazebo simulation | `launch/gazebo.launch.py`, `worlds/` |
| Navigation | `launch/navigation.launch.py`, `launch/online_mapping.launch.py`, `config/nav2_params.yaml`, `maps/` |
| MoveIt 2 / grasping | `launch/move_group.launch.py`, `launch/carry_mission.py`, `scripts/simple_grasping.cpp`, `config/moveit_controllers.yaml` |
| Teleoperation & autonomy | `scripts/manual_control.py`, `scripts/autonomous_nav.py` |
| Interaction | `scripts/gesture_control.py`, `scripts/voice_control.py` |

## Build & Run

Requires ROS 2 Humble with Gazebo, Nav2, MoveIt 2 and `ros2_control` installed.

```bash
cd ros2_ws
colcon build --symlink-install
source install/setup.bash
ros2 launch my_chassis_pkg gazebo.launch.py
```

Other entry points:

```bash
ros2 launch my_chassis_pkg navigation.launch.py
ros2 launch my_chassis_pkg move_group.launch.py
ros2 launch my_chassis_pkg online_mapping.launch.py
```

Generated `build/`, `install/` and `log/` directories are ignored via `.gitignore`.

## Documentation

- `docs/final-report.pdf` — full project report
- `docs/presentation.pptx` — presentation slides
- `docs/project-proposal.pdf` — course project requirements
- `docs/lab-reports/` — session lab reports
