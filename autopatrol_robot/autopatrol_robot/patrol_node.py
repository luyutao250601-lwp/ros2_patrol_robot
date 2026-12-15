import rclpy
from geometry_msgs.msg import PoseStamped, Pose
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from tf2_ros import TransformListener, Buffer
from tf_transformations import euler_from_quaternion, quaternion_from_euler
from rclpy.duration import Duration
from autopatrol_interfaces.srv import SpeechText
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2


class PatrolNode(BasicNavigator):
    def __init__(self, node_name='patrol_node'):
        super().__init__(node_name)
        # 导航相关定义
        self.declare_parameter('initial_point', [0.0, 0.0, 0.0])
        self.declare_parameter('target_points', [0.0, 0.0, 0.0, 1.0, 1.0, 1.57])
        self.declare_parameter('img_save_path', '')
        self.initial_point_ = self.get_parameter('initial_point').value
        self.target_points_ = self.get_parameter('target_points').value
        self.image_save_path = self.get_parameter('img_save_path').value
        self.buffer_ = Buffer()
        self.listener_ = TransformListener(self.buffer_, self)
        # 语音合成客户端
        self.speech_client_ = self.create_client(SpeechText, 'speech_text')
        self.cv_bridge_ = CvBridge()
        self.latest_img_ = None
        self.img_sub_ = self.create_subscription(Image, '/camera_sensor/image_raw', self.img_callback, 10)
        
        
    def get_pose_by_xyyaw(self, x, y, yaw):
        """通过 x, y, yaw 合成 PoseStamped"""
        pose = PoseStamped()
        pose.header.frame_id = 'map'
        pose.pose.position.x = x
        pose.pose.position.y = y
        rotation_quat = quaternion_from_euler(0.0, 0.0, yaw)
        pose.pose.orientation.x = rotation_quat[0]
        pose.pose.orientation.y = rotation_quat[1]
        pose.pose.orientation.z = rotation_quat[2]
        pose.pose.orientation.w = rotation_quat[3]
        return pose
    
        
    def init_robot_pose(self):
        """初始化机器人位姿"""
        # 从参数获取初始化点
        self.initial_point_ = self.get_parameter('initial_point').value
        self.setInitialPose(self.get_pose_by_xyyaw(*self.initial_point_))
        self.waitUntilNav2Active()     # 等待导航2启动
        
        
    def get_target_points(self):
        """通过参数值获取目标点集合"""
        points = []
        self.target_points_ = self.get_parameter('target_points').value
        for index in range(int(len(self.target_points_) / 3)):
            x = self.target_points_[index * 3]
            y = self.target_points_[index * 3 + 1]
            yaw = self.target_points_[index * 3 + 2]
            points.append([x, y, yaw])
            self.get_logger().info(f'获取到目标点：{index} -> ({x}, {y}, {yaw})')
        return points
        
        
    def nav_to_target(self, target_point):
        """导航到指定位姿"""
        self.goToPose(target_point)
        while not self.isTaskComplete():
            feedback = self.getFeedback()
            self.get_logger().info(
                f'预计： {Duration.from_msg(feedback.estimated_time_remaining).nanoseconds / 1e9} s 后到达'
            )
            # 超时自动取消
            if Duration.from_msg(feedback.navigation_time) > Duration(seconds=600.0):
                self.cancelTask()
                    
        # 最终结果判断
        result = self.getResult()
        if result == TaskResult.SUCCEEDED:
            self.get_logger().info('导航结果：成功')
        elif result == TaskResult.CANCELED:
            self.get_logger().warn('导航结果：被取消')
        elif result == TaskResult.FAILED:
            self.get_logger().error('导航结果：失败')
        else:
            self.get_logger().error('导航结果：返回状态无效')

        
    def get_current_pose(self):
        """通过TF获取当前位姿"""
        while rclpy.ok():
            try:
                tf = self.buffer_.lookup_transform('map', 'base_footprint', rclpy.time.Time(seconds=0.0), rclpy.time.Duration(seconds=1.0))
                transform = tf.transform
                rotation_euler = euler_from_quaternion([
                    transform.rotation.x, 
                    transform.rotation.y, 
                    transform.rotation.z, 
                    transform.rotation.w
                ])
                self.get_logger().info(f'平移：{transform.translation}, 旋转四元数：{transform.rotation}, 旋转欧拉角：{rotation_euler}')
                return transform
            except Exception as e:
                self.get_logger().warn(f'不能够获取坐标变换，原因：{e}')
                
                
    def speech_text(self, text):
        """调用服务合成语言"""
        while not self.speech_client_.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('语音合成服务未上线，等待中......')
            
        request = SpeechText.Request()
        request.text = text
        future = self.speech_client_.call_async(request)
        rclpy.spin_until_future_complete(self, future)
        if future.result() is not None:
            response = future.result()
            if response.result:
                self.get_logger().info(f'语音合成成功：{text}')
            else:
                self.get_logger().warn(f'语音合成失败：{text}')
        else:
            self.get_logger().warn('语音合成服务响应失败')
            
            
    def img_callback(self, msg):
        """将最新的消息放到 latest_img 中"""
        self.latest_img_ = msg
        
        
    def record_img(self):
        """记录图像"""
        if self.latest_img_ is not None:
            pose = self.get_current_pose()
            cv_image = self.cv_bridge_.imgmsg_to_cv2(self.latest_img_)
            cv2.imwrite(
                f'{self.image_save_path}image_{pose.translation.x:3.2f}_{pose.translation.y:3.2f}.png', 
                cv_image
            )
    
    
def main():
    rclpy.init()
    patrol_node = PatrolNode()
    patrol_node.speech_text('正在准备初始化位置')
    patrol_node.init_robot_pose()
    patrol_node.speech_text('初始化位置完成，开始自动巡逻')
    
    while rclpy.ok():
        points = patrol_node.get_target_points()
        for point in points:
            x, y, yaw = point[0], point[1], point[2]
            target_pose = patrol_node.get_pose_by_xyyaw(x, y, yaw)
            patrol_node.speech_text(f'正在前往目标点：{x}, {y}目标点')
            patrol_node.nav_to_target(target_pose)
            patrol_node.speech_text(f'已到达目标点：{x}, {y}目标点，准备记录图像')
            patrol_node.record_img()
            patrol_node.speech_text(f'图像已记录完成，准备前往下一个目标点')
    rclpy.shutdown()