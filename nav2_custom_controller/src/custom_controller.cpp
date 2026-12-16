#include "nav2_custom_controller/custom_controller.hpp"
#include "nav2_core/planner_exceptions.hpp"
#include <memory>
#include <string>
#include "nav2_util/node_utils.hpp"
#include "nav2_util/geometry_utils.hpp"
#include <algorithm>
#include <chrono>
#include <iostream>
#include <thread>


namespace nav2_custom_controller 
{
void CustomController::configure(
    const rclcpp_lifecycle::LifecycleNode::WeakPtr & parent, std::string name,
    std::shared_ptr<tf2_ros::Buffer> tf,
    std::shared_ptr<nav2_costmap_2d::Costmap2DROS> costmap_ros) 
    {
        node_ = parent.lock();
        tf_ = tf;
        costmap_ros_ = costmap_ros;
        plugin_name_ = name;
        
        // 声明并获取参数，设置最大线速度和最大角速度
        nav2_util::declare_parameter_if_not_declared(node_, plugin_name_ + ".max_linear_speed", rclcpp::ParameterValue(0.1));
        nav2_util::declare_parameter_if_not_declared(node_, plugin_name_ + ".max_angular_speed", rclcpp::ParameterValue(1.0));
        node_->get_parameter(plugin_name_ + ".max_linear_speed", max_linear_speed_);
        node_->get_parameter(plugin_name_ + ".max_angular_speed", max_angular_speed_);
    }

void CustomController::cleanup() {
    RCLCPP_INFO(node_->get_logger(), "清理控制器：%s 类型为 nav2_custom_controller::CustomController", plugin_name_.c_str());
}

void CustomController::activate() {
    RCLCPP_INFO(node_->get_logger(), "激活控制器：%s 类型为 nav2_custom_controller::CustomController", plugin_name_.c_str());
}

void CustomController::deactivate() {
    RCLCPP_INFO(node_->get_logger(), "停用控制器：%s 类型为 nav2_custom_controller::CustomController", plugin_name_.c_str());
}

geometry_msgs::msg::TwistStamped CustomController::computeVelocityCommands(
    const geometry_msgs::msg::PoseStamped & pose, const geometry_msgs::msg::Twist & , nav2_core::GoalChecker * ) {
        if (global_plan_.poses.empty()) {
            throw nav2_core::PlannerException("收到长度为零的路径");
        }

        geometry_msgs::msg::PoseStamped pose_in_globalframe;
        if (!nav2_util::transformPoseInTargetFrame(
                pose, pose_in_globalframe, *tf_, global_plan_.header.frame_id)) {
            throw nav2_core::PlannerException("无法将机器人姿态转换为全局计划的坐标系");
        }

        const auto target_pose = getNearestTargetPose(pose_in_globalframe);
        const double angle_diff = calculateAngleDifference(pose_in_globalframe, target_pose);

        geometry_msgs::msg::TwistStamped cmd_vel;
        if (std::abs(angle_diff) > 0.3) {
            cmd_vel.twist.linear.x = 0.0;
            cmd_vel.twist.angular.z = std::clamp(angle_diff, -max_angular_speed_, max_angular_speed_);
        } else {
            cmd_vel.twist.linear.x = max_linear_speed_;
            cmd_vel.twist.angular.z = 0.0;
        }
        RCLCPP_INFO(node_->get_logger(), "控制器：%s 发送速度 (%f %f)", plugin_name_.c_str(),cmd_vel.twist.linear.x, cmd_vel.twist.angular.z);
        return cmd_vel;
}

void CustomController::setSpeedLimit(const double & speed_limit, const bool & percentage) {
    (void) speed_limit;
    (void) percentage;
}

void CustomController::setPlan(const nav_msgs::msg::Path & path) {
    global_plan_ = path;
}

geometry_msgs::msg::PoseStamped CustomController::getNearestTargetPose(
    const geometry_msgs::msg::PoseStamped & current_pose) {
        auto & poses = global_plan_.poses;
        if (poses.empty()) {
            return current_pose;
        }

        const auto & position = current_pose.pose.position;
        std::size_t nearest_pose_index = 0;
        double nearest_distance_squared = std::numeric_limits<double>::infinity();
        for (std::size_t i = 0; i < poses.size(); ++i) {
            const auto & candidate = poses[i].pose.position;
            const double dx = candidate.x - position.x;
            const double dy = candidate.y - position.y;
            const double distance_squared = dx * dx + dy * dy;
            if (distance_squared < nearest_distance_squared) {
                nearest_distance_squared = distance_squared;
                nearest_pose_index = i;
            }
        }

        poses.erase(poses.begin(), poses.begin() + nearest_pose_index);
        return poses[poses.size() == 1 ? 0 : 1];
}

double CustomController::calculateAngleDifference(
    const geometry_msgs::msg::PoseStamped & current_pose,
    const geometry_msgs::msg::PoseStamped & target_pose) {
        const double current_robot_yaw = tf2::getYaw(current_pose.pose.orientation);
        const double target_angle = std::atan2(target_pose.pose.position.y - current_pose.pose.position.y,
                                               target_pose.pose.position.x - current_pose.pose.position.x);
        double angle_diff = target_angle - current_robot_yaw;
        while (angle_diff > M_PI) {
            angle_diff -= 2.0 * M_PI;
        }
        while (angle_diff < -M_PI) {
            angle_diff += 2.0 * M_PI;
        }
        return angle_diff;
}
}   // namespace nav2_custom_controller

#include "pluginlib/class_list_macros.hpp"
PLUGINLIB_EXPORT_CLASS(nav2_custom_controller::CustomController, nav2_core::Controller)
