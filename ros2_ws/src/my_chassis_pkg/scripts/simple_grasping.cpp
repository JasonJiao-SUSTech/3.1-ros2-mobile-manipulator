/**
 * simple_grasping.cpp
 * 机器人抓取任务节点
 */
#include <rclcpp/rclcpp.hpp>
#include <geometry_msgs/msg/twist.hpp>
#include <trajectory_msgs/msg/joint_trajectory.hpp>
#include <chrono>
#include <thread>
#include <vector>

using namespace std::chrono_literals;

class GraspingNode : public rclcpp::Node
{
public:
    GraspingNode() : Node("grasping_controller")
    {
        // 1. 初始化发布者
        // 底盘控制发布者
        cmd_vel_pub_ = this->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel", 10);
        
        // 机械臂控制发布者 (根据你的URDF插件配置，话题是 /set_joint_trajectory)
        arm_pub_ = this->create_publisher<trajectory_msgs::msg::JointTrajectory>("/set_joint_trajectory", 10);

        // 使用定时器触发任务流程
        timer_ = this->create_wall_timer(1s, std::bind(&GraspingNode::mission_callback, this));
        
        RCLCPP_INFO(this->get_logger(), "抓取任务节点已启动，等待执行...");
    }

private:
    rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr cmd_vel_pub_;
    rclcpp::Publisher<trajectory_msgs::msg::JointTrajectory>::SharedPtr arm_pub_;
    rclcpp::TimerBase::SharedPtr timer_;
    
    int step_ = 0; // 任务步骤计数器

    // 发送底盘速度指令
    void send_cmd_vel(double linear, double angular) {
        auto msg = geometry_msgs::msg::Twist();
        msg.linear.x = linear;
        msg.angular.z = angular;
        cmd_vel_pub_->publish(msg);
    }

    // 发送机械臂关节指令
    // 参数顺序: joint1, joint2, joint3, joint4, finger
    void send_arm_command(std::vector<double> positions, double duration_sec) {
        auto msg = trajectory_msgs::msg::JointTrajectory();
        
        // 必须与URDF中的关节名称严格对应
        msg.joint_names = {"joint1", "joint2", "joint3", "joint4", "finger_left_joint"};
        
        auto point = trajectory_msgs::msg::JointTrajectoryPoint();
        point.positions = positions;
        point.time_from_start.sec = (int)duration_sec;
        point.time_from_start.nanosec = (duration_sec - (int)duration_sec) * 1e9;
        
        msg.points.push_back(point);
        arm_pub_->publish(msg);
    }

    void mission_callback()
    {
        // 简单的开环时序控制
        // 注意：实际项目中通常配合里程计(Odometry)反馈，这里为了简化代码使用时间控制
        
        // Step 0: 准备阶段 (归位机械臂，张开夹爪)
        if (step_ == 0) {
            RCLCPP_INFO(this->get_logger(), "Step 0: 机械臂归位，张开夹爪");
            // joint1=0, joint2=0, joint3=0, joint4=0, finger=0.03(Open)
            send_arm_command({0.0, 0.0, 0.0, 0.0, 0.03}, 2.0);
            step_++;
        }
        // Step 1: 旋转对准目标
        // 目标在 (0, 0.5)，机器人朝向X轴，需左转90度 (PI/2 = 1.57)
        // 假设角速度 0.5 rad/s，需要跑约 3.14秒
        else if (step_ == 1) {
            RCLCPP_INFO(this->get_logger(), "Step 1: 旋转对准目标 (左转90度)");
            send_cmd_vel(0.0, 0.5);
            // 延时让其旋转到位，这里利用Timer的周期，实际逻辑在下一个if停止
            // 为简化，我们在同一个step里做非阻塞很难，这里使用简化的逻辑：
            // 这是一个演示性质的开环控制
        }
        else if (step_ == 4) { // 约3秒后 (Timer是1Hz，所以跳过几个周期)
            RCLCPP_INFO(this->get_logger(), "Step 1 完成: 停止旋转");
            send_cmd_vel(0.0, 0.0);
            step_++;
        }
        // Step 2: 前进接近目标
        // 目标距离约 0.5m，机械臂前伸距离约 0.2m，所以车体需要前进约 0.3m
        // 速度 0.1 m/s，需要 3秒
        else if (step_ == 5) {
            RCLCPP_INFO(this->get_logger(), "Step 2: 前进接近目标");
            send_cmd_vel(0.1, 0.0);
        }
        else if (step_ == 8) { // 3秒后
            RCLCPP_INFO(this->get_logger(), "Step 2 完成: 停车");
            send_cmd_vel(0.0, 0.0);
            step_++;
        }
        // Step 3: 机械臂去抓取姿态
        else if (step_ == 9) {
            RCLCPP_INFO(this->get_logger(), "Step 3: 伸出手臂准备抓取");
            // 这是一个简单的逆运动学估算：
            // J2下压, J3调整, J4放平, 夹爪保持张开(0.03)
            // 姿态需根据实际物理调试，以下为估值:
            send_arm_command({0.0, 0.5, 0.8, -1.3, 0.03}, 2.0);
            step_++;
        }
        // Step 4: 闭合夹爪
        else if (step_ == 12) { // 给机械臂2秒运动时间
            RCLCPP_INFO(this->get_logger(), "Step 4: 闭合夹爪 (抓取物体)");
            // 保持关节角度不变，只改变 finger -> 0.0 (Closed)
            send_arm_command({0.0, 0.5, 0.8, -1.3, 0.0}, 1.0);
            step_++;
        }
        // Step 5: 抬起物体
        else if (step_ == 14) {
            RCLCPP_INFO(this->get_logger(), "Step 5: 抬起物体");
            // J2 抬起，其他联动
            send_arm_command({0.0, 0.0, 0.0, 0.0, 0.0}, 2.0);
            step_++;
        }
        else if (step_ == 16) {
            RCLCPP_INFO(this->get_logger(), "任务完成！");
            timer_->cancel(); // 停止定时器
        }
        
        // 简单的计数器增加，用于处理延时逻辑（非阻塞延时）
        if(step_ > 0 && step_ < 20) step_++;
    }
};

int main(int argc, char **argv)
{
    rclcpp::init(argc, argv);
    auto node = std::make_shared<GraspingNode>();
    rclcpp::spin(node);
    rclcpp::shutdown();
    return 0;
}

