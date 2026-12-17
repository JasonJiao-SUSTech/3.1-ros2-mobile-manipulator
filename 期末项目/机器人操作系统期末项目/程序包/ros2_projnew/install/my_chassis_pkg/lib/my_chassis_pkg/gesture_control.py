#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import cv2
import mediapipe as mp

class GestureCommander(Node):
    def __init__(self):
        super().__init__('gesture_commander')
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        
        # MediaPipe 初始化
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5)
        self.mp_draw = mp.solutions.drawing_utils
        
        # 打开摄像头
        self.cap = cv2.VideoCapture(0) # 如果是虚拟机，请确保摄像头已连接
        
        self.timer = self.create_timer(0.05, self.process_frame)
        self.get_logger().info("手势控制已启动！\n食指=前进, 大拇指=转向, 握拳=停止")

    def process_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        # 镜像翻转并转为RGB
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        results = self.hands.process(rgb_frame)
        
        twist = Twist()
        status_text = "STOP"

        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                
                # 获取关键点坐标
                landmarks = hand_landmarks.landmark
                
                # 食指 (8尖, 6根)
                index_up = landmarks[8].y < landmarks[6].y
                
                # 中指 (12尖, 10根)
                middle_up = landmarks[12].y < landmarks[10].y
                
                # 无名指 (16尖, 14根)
                ring_down = landmarks[16].y > landmarks[14].y
                
                # 小指 (20尖, 18根) - 新增判断，防止五指张开时误判
                pinky_down = landmarks[20].y > landmarks[18].y
                
                # 大拇指 (4尖, 2根)
                thumb_tip_x = landmarks[4].x
                thumb_base_x = landmarks[2].x
                
                # --- 逻辑控制 ---
                
                # 1. 前进：仅食指伸出 (☝️)
                if index_up and not middle_up and ring_down and pinky_down:
                    twist.linear.x = 0.4
                    status_text = "FORWARD"
                    
                # 2. 后退：食指 + 中指伸出 (✌️ 剪刀手)
                elif index_up and middle_up and ring_down and pinky_down:
                    twist.linear.x = -0.3  # 负数表示后退
                    status_text = "BACKWARD"
                    
                # 3. 左转：大拇指指向左边 (👍 向左)
                # 注意：这里加了限制，防止做剪刀手时误触转向
                elif not middle_up and thumb_tip_x < thumb_base_x - 0.05: 
                    twist.angular.z = 0.8
                    status_text = "LEFT"
                    
                # 4. 右转：大拇指指向右边 (👍 向右)
                elif not middle_up and thumb_tip_x > thumb_base_x + 0.05:
                    twist.angular.z = -0.8
                    status_text = "RIGHT"
                    
                # 5. 停止：其他情况 (握拳、五指张开等)
                else:
                    twist.linear.x = 0.0
                    twist.angular.z = 0.0
                    status_text = "STOP"

        self.publisher_.publish(twist)
        
        # 在画面上显示状态
        cv2.putText(frame, f"CMD: {status_text}", (10, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        cv2.imshow("Gesture Control", frame)
        cv2.waitKey(1)

    def __del__(self):
        self.cap.release()

def main(args=None):
    rclpy.init(args=args)
    node = GestureCommander()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

