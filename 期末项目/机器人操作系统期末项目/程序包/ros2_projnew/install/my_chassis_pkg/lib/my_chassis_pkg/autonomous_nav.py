#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist

class AutoNavNode(Node):
    def __init__(self):
        super().__init__('autonomous_navigation')
        self.subscription = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, 10)
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        self.move_cmd = Twist()
        self.get_logger().info('=== 自主导航节点已启动 (v2.0) ===')

    def scan_callback(self, msg):
        # 1. 获取正前方数据 (正前方是 index 180 附近)
        # 我们取前方 40 度范围的数据
        # ranges 长度 360, 180 是正前
        scan_width = 20
        front_indices = range(180 - scan_width, 180 + scan_width)
        
        min_dist = 10.0
        for i in front_indices:
            # 过滤 inf 和 0.0 (有些雷达无数据是0)
            if msg.ranges[i] > 0.01 and msg.ranges[i] < min_dist:
                min_dist = msg.ranges[i]

        # 2. 控制逻辑
        safe_dist = 0.8  # 增加安全距离
        
        if min_dist < safe_dist:
            # 避障模式
            self.move_cmd.linear.x = 0.0
            self.move_cmd.angular.z = 0.8  # 增加旋转速度
            self.get_logger().info(f'[避障] 前方 {min_dist:.2f}m 有障碍 -> 左转中...')
        else:
            # 直行模式
            self.move_cmd.linear.x = 0.4
            self.move_cmd.angular.z = 0.0
            # 每隔一点时间打印一次，证明还活着
            # (这里为了不刷屏，我们就不打印了，但你可以把下面这行注释取消来调试)
            # self.get_logger().info(f'[直行] 前方 {min_dist:.2f}m 安全', throttle_duration_sec=1.0)

        self.publisher_.publish(self.move_cmd)

def main(args=None):
    rclpy.init(args=args)
    node = AutoNavNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

