# 基于 ROS 2 和 Navigation 2 的自动巡检机器人
## 1.项目介绍
本项目基于 ROS 2 和 Navigation 2 设计了一个自动巡检机器人仿真功能。

该巡检机器人要能够在不同的目标点之间循环移动，每到达一个目标点后首先通过语音播放功能播放到达的目标点信息，接着通过摄像头采集一张实时的图像并保存到本地。

各功能包功能如下：
- fishbot_description 机器人描述文件，包含仿真相关配置
- fishbot_navigation 机器人导航功能包，包含导航相关配置
- fishbot_application 机器人应用功能包，包含语音播放和图像采集功能
- autopatrol——interfaces 机器人自动巡检接口功能包，包含自动巡检相关接口
- autopatrol_robot 机器人自动巡检实现功能包
- nav2_custom_controller 机器人自定义控制器插件功能包，包含自定义控制器实现
- nav2_custom_planner 机器人自定义规划器插件功能包，包含自定义规划器实现

## 2.使用方法
本项目开发平台信息如下：

- 系统版本：Ubuntu 24.04
- ROS 版本：ROS 2 Jazzy
- Gazebo 版本：Gazebo Harmonic

### 2.1 安装依赖

本项目建图采用 slam-toolbox，导航采用 Navigation 2，仿真采用 Gazebo，运动控制采用 ros2-control 实现，构建之前请先安装依赖，指令如下：

1. 安装 SLAM 和 Navigation 2
```
sudo apt install ros-jazzy-nav2-bringup ros-jazzy-slam-toolbox
```

2. 安装仿真相关功能包
```
sudo apt install ros-jazzy-robot-state-publisher  ros-jazzy-joint-state-publisher
ros-jazzy-gazebo-ros-pkgs
ros-jazzy-ros2-controllers
ros-jazzy-xacro
```

3. 安装语音播放和图像相关功能包
```
sudo apt install python2-pip -y
sudo apt install espeak-ng -y
sudo pip3 install espeakng
sudo apt install ros-jazzy-tf-transformations
sudo pip3 install transforms3d
```

### 2.2 运行
安装完成依赖后，可以使用 colcon 工具进行构建和运行
构建功能包
```
colcon build
```
新建终端，运行仿真
```
source intall/setup.bash
ros2 launch fishbot_description gazebo_sim.launch.py
```

新建终端，运行导航
```
source intall/setup.bash
ros2 launch fishbot_navigation2 navigation2.launch.py
```

新建终端，运行自动巡检
```
source intall/setup.bash
ros2 launch autopatrol_robot autopatrol.launch.py
```
## 3.作者
- [Yutao Lu](https://github.com/luyutao250601-lwp)