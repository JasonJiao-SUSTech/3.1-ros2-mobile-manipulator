#!/usr/bin/env python3
import sys
import select  # <--- 修正：导入 select 模块
import termios
import tty
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint
from builtin_interfaces.msg import Duration

msg = """
--------------------------------------------------
My Robot Manual Control Interface
--------------------------------------------------
移动底盘:
   w
 a s d    (w/s: 前后, a/d: 旋转, 空格: 刹车)

控制机械臂 (按键加/减角度):
   1 / 2 :  腰部旋转 (Base Yaw)
   3 / 4 :  大臂俯仰 (Shoulder Pitch)
   5 / 6 :  小臂俯仰 (Elbow Pitch)
   7 / 8 :  腕部俯仰 (Wrist Pitch)

控制夹爪:
   9 :  张开 (Open)
   0 :  闭合 (Close / Grasp)

q : 退出程序
--------------------------------------------------
"""

class Commander(Node):
    def __init__(self):
        super().__init__('manual_commander')
        self.pub_vel = self.create_publisher(Twist, '/cmd_vel', 10)
        self.pub_arm = self.create_publisher(JointTrajectory, '/set_joint_trajectory', 10)
        
        self.joint_positions = {
            'joint1': 0.0,
            'joint2': 0.0,
            'joint3': 0.0,
            'joint4': 0.0,
            'gripper': 0.03
        }

    def send_vel(self, v, w):
        twist = Twist()
        twist.linear.x = float(v)
        twist.angular.z = float(w)
        self.pub_vel.publish(twist)

    def send_arm(self):
        traj = JointTrajectory()
        traj.joint_names = [
            'joint1', 'joint2', 'joint3', 'joint4', 
            'finger_left_joint', 'finger_right_joint'
        ]
        point = JointTrajectoryPoint()
        point.positions = [
            self.joint_positions['joint1'],
            self.joint_positions['joint2'],
            self.joint_positions['joint3'],
            self.joint_positions['joint4'],
            self.joint_positions['gripper'],
            -self.joint_positions['gripper']
        ]
        point.time_from_start = Duration(sec=0, nanosec=500000000)
        traj.points = [point]
        self.pub_arm.publish(traj)
        
        # 刷新同一行状态显示
        sys.stdout.write(f"\rArm: [{self.joint_positions['joint1']:.1f}, {self.joint_positions['joint2']:.1f}, {self.joint_positions['joint3']:.1f}] Gripper: {self.joint_positions['gripper']:.2f}   ")
        sys.stdout.flush()

# === 修正后的键盘读取函数 ===
def get_key(settings):
    tty.setraw(sys.stdin.fileno())
    # 使用 select.select 而不是 termios.select
    rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
    if rlist:
        key = sys.stdin.read(1)
    else:
        key = ''
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key

def main():
    rclpy.init()
    commander = Commander()
    settings = termios.tcgetattr(sys.stdin) # 保存终端设置

    try:
        commander.send_arm() # 初始归位
        print(msg)
        
        while True:
            key = get_key(settings)
            
            if key == 'q':
                break
                
            # --- 底盘逻辑 ---
            target_v = 0.0
            target_w = 0.0
            dirty_base = False
            
            if key == 'w': target_v = 0.4; dirty_base = True
            elif key == 's': target_v = -0.4; dirty_base = True
            elif key == 'a': target_w = 0.8; dirty_base = True
            elif key == 'd': target_w = -0.8; dirty_base = True
            elif key == ' ': target_v = 0.0; target_w = 0.0; dirty_base = True
            
            if dirty_base:
                commander.send_vel(target_v, target_w)
                
            # --- 机械臂逻辑 ---
            dirty_arm = False
            jp = commander.joint_positions
            
            if key == '1': jp['joint1'] += 0.1; dirty_arm = True
            elif key == '2': jp['joint1'] -= 0.1; dirty_arm = True
            elif key == '3': jp['joint2'] += 0.1; dirty_arm = True
            elif key == '4': jp['joint2'] -= 0.1; dirty_arm = True
            elif key == '5': jp['joint3'] += 0.1; dirty_arm = True
            elif key == '6': jp['joint3'] -= 0.1; dirty_arm = True
            elif key == '7': jp['joint4'] += 0.1; dirty_arm = True
            elif key == '8': jp['joint4'] -= 0.1; dirty_arm = True
            elif key == '9': jp['gripper'] = 0.03; dirty_arm = True
            elif key == '0': jp['gripper'] = 0.00; dirty_arm = True
            
            if dirty_arm:
                commander.send_arm()

            rclpy.spin_once(commander, timeout_sec=0.01)

    except Exception as e:
        print(e)

    finally:
        commander.send_vel(0.0, 0.0) # 停车
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings) # 恢复终端
        commander.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

