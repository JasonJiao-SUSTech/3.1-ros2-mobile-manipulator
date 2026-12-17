#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import speech_recognition as sr

class VoiceCommander(Node):
    def __init__(self):
        super().__init__('voice_commander')
        self.publisher_ = self.create_publisher(Twist, '/cmd_vel', 10)
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()
        
        # 调整麦克风降噪
        try:
            with self.mic as source:
                self.get_logger().info("正在校准环境噪音...请保持安静 1 秒")
                self.recognizer.adjust_for_ambient_noise(source, duration=1.0)
                self.get_logger().info("校准完成！请用普通话发出指令: '前进', '后退', '左转', '右转', '停止'")
        except Exception as e:
            self.get_logger().error(f"麦克风初始化失败: {str(e)}")

        # 定时器，定期听取指令
        self.timer = self.create_timer(0.1, self.listen_loop)

    def listen_loop(self):
        try:
            with self.mic as source:
                # 监听，设置较短的超时以防止程序卡死
                audio = self.recognizer.listen(source, timeout=2.0, phrase_time_limit=3.0)
            
            self.get_logger().info("正在识别...")
            # 关键修改：language='zh-CN' 使用中文识别
            text = self.recognizer.recognize_google(audio, language='zh-CN')
            self.get_logger().info(f"听到: {text}")
            self.process_command(text)
            
        except sr.WaitTimeoutError:
            pass # 没说话
        except sr.UnknownValueError:
            pass # 没听清
        except sr.RequestError:
            self.get_logger().error("网络错误，无法连接 Google 语音服务")
        except Exception as e:
            # 忽略一些无关紧要的音频错误
            pass

    def process_command(self, text):
        twist = Twist()
        cmd_valid = False
        
        # 简单的关键词匹配 (包含关键词即可触发)
        if '前进' in text or '向前' in text:
            twist.linear.x = 0.3
            cmd_valid = True
        elif '后退' in text or '向后' in text:
            twist.linear.x = -0.3
            cmd_valid = True
        elif '左转' in text or '向左' in text:
            twist.angular.z = 0.5
            cmd_valid = True
        elif '右转' in text or '向右' in text:
            twist.angular.z = -0.5
            cmd_valid = True
        elif '停止' in text or '停' in text:
            twist.linear.x = 0.0
            twist.angular.z = 0.0
            cmd_valid = True

        if cmd_valid:
            self.publisher_.publish(twist)
            self.get_logger().info(f"执行中文指令: Linear={twist.linear.x}, Angular={twist.angular.z}")

def main(args=None):
    rclpy.init(args=args)
    node = VoiceCommander()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

