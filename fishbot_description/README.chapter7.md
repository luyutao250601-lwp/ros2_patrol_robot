# 第七章官方场景在 Gazebo Harmonic 中的迁移

## 来源和文件

三份原文件来自[鱼香 ROS 配套仓库的固定提交](https://github.com/fishros/ros2bookcode/tree/eae7589392c2a3f647ada698c837297906dff77a/chapt7/chapt7_ws/src/fishbot_description/world)。本地归档与上游的 Git blob 哈希一致。

| 文件 | 作用 |
| --- | --- |
| [reference/chapter7_classic/custom_room.world](reference/chapter7_classic/custom_room.world) | 官方世界原文件，含建筑、家具、障碍物和 Classic 保存的运行状态。 |
| [reference/chapter7_classic/room/model.sdf](reference/chapter7_classic/room/model.sdf)、[model.config](reference/chapter7_classic/room/model.config) | 官方独立房间模型及配置。它和世界中内嵌模型的 10 段墙位姿、尺寸一致。运行用的世界沿用内嵌模型，保留其中更完整的碰撞表面参数。 |
| [world/chapter7_room.sdf](world/chapter7_room.sdf) | Harmonic 世界。保留官方的 14 个场景模型、65 个碰撞体和 59 个可视几何体。 |
| [world/chapter7_assets/](world/chapter7_assets/) | 桌子 DAE 原网格、两张桌子纹理和 Classic 木纹。网格仅调整贴图 URI，顶点、三角面和 UV 保持原样。[资源署名和许可](world/chapter7_assets/THIRD_PARTY.md) |
| [launch/gazebo_sim.launch.py](launch/gazebo_sim.launch.py) | 新增 `world` 参数，支持已安装的世界文件名或绝对路径。默认仍为 `custom_room.sdf`。 |
| [env-hooks/gz_sim_resource_path.dsv.in](env-hooks/gz_sim_resource_path.dsv.in)、[CMakeLists.txt](CMakeLists.txt)、[package.xml](package.xml) | 将安装后的 `share/fishbot_description/world` 放到 `GZ_SIM_RESOURCE_PATH` 前面，保留已有搜索路径。清单声明现有 launch 使用的 `ros_gz_sim` 运行依赖。 |

## 官方尺寸和位姿

位置单位为米，姿态单位为弧度。房间模型世界原点为 `(-0.972666, -0.903877, 0)`，其旋转为零。各墙体的几何中心在各自链接原点正上方 1.25 m，所有墙厚 0.15 m、高 2.5 m，滚转和俯仰均为零。

| 墙体 | 长度 | 链接在房间内的 x, y | 碰撞体世界中心 x, y, z | 偏航 |
| --- | ---: | --- | --- | ---: |
| Wall_66 | 19 | 0.013921, 5.50955 | −0.958745, 4.605673, 1.25 | 0 |
| Wall_67 | 11.25 | 9.43892, −0.040455 | 8.466254, −0.944332, 1.25 | −1.5708 |
| Wall_68 | 19 | 0.013921, −5.59046 | −0.958745, −6.494337, 1.25 | 3.14159 |
| Wall_69 | 11.25 | −9.41108, −0.040455 | −10.383746, −0.944332, 1.25 | 1.5708 |
| Wall_71 | 4.75 | −1.11769, 3.29046 | −2.090356, 2.386583, 1.25 | −1.5708 |
| Wall_72 | 6.75 | −4.41769, 0.990456 | −5.390356, 0.086579, 1.25 | 3.14159 |
| Wall_79 | 3.47722 | 0.391784, −3.86799 | −0.580882, −4.771867, 1.25 | 1.5708 |
| Wall_80 | 7.5 | 4.06678, −2.24484 | 3.094114, −3.148717, 1.25 | 0 |
| Wall_85 | 6.25 | −6.38892, −1.80969 | −7.361586, −2.713567, 1.25 | 0 |
| Wall_86 | 2.75 | −3.33892, −3.10969 | −4.311586, −4.013567, 1.25 | −1.5708 |

下表的尺寸是各模型碰撞体合并后的外接尺寸，仅用于说明。SDF 中仍保留每块板、桌柱和桌脚各自的几何和位置。

| 模型 | 总尺寸 x × y × z | 世界原点 x, y, z | 滚转, 俯仰, 偏航 |
| --- | --- | --- | --- |
| bookshelf | 0.92 × 0.405 × 1.2 | 7.91236, 4.68506, 0 | 0, 0, 0 |
| cabinet | 0.47 × 0.49 × 1.02 | −4.31975, 4.20897, 0 | 0, 0, 0 |
| cabinet_0 | 0.47 × 0.49 × 1.02 | −5.63889, 4.25649, 0 | 0, 0, 0 |
| cabinet_1 | 0.47 × 0.49 × 1.02 | −0.201253, −3.92041, 0 | 0, 0, 0 |
| cabinet_2 | 0.47 × 0.49 × 1.02 | −0.211824, −5.1227, 0 | 0, 0, 0 |
| cabinet_3 | 0.47 × 0.49 × 1.02 | −8.8359, −3.13197, 0 | 0, 0, 0 |
| cabinet_4 | 0.47 × 0.49 × 1.02 | −7.80202, −3.07286, 0 | 0, 0, 0 |
| cafe_table | 0.913 × 0.913 × 0.775 | −4.89593, 2.8545, 0 | 0, 0, 0 |
| cafe_table_0 | 0.913 × 0.913 × 0.775 | 3.54156, 1.36869, 0 | 0, 0, 0 |
| cafe_table_1 | 0.913 × 0.913 × 0.775 | 4.46016, 1.36814, 0 | 0, 0, 0 |
| unit_box | 1 × 1 × 1 | −0.958121, 2.77839, 0.5 | 0, 0, 0 |
| unit_cylinder | 直径 1，高 1 | −0.961048, 0.717233, 0.499993 | −0.000003, −0.000004, 0 |

书架的 7 个碰撞体、每个柜子的 6 个碰撞体和每张桌子的 3 个碰撞体如下。同类实例中的零件几何相同。下面的中心使用模型局部坐标，旋转为零。

| 零件 | 尺寸 x × y × z | 中心 x, y, z |
| --- | --- | --- |
| 书架背板 | 0.9 × 0.01 × 1.2 | 0, 0.005, 0.6 |
| 书架左右侧板 | 各 0.02 × 0.4 × 1.2 | ±0.45, −0.195, 0.6 |
| 书架底板 | 0.88 × 0.4 × 0.06 | 0, −0.195, 0.03 |
| 书架顶板和两块层板 | 各 0.88 × 0.4 × 0.02 | 0, −0.195, 1.19 / 0.43 / 0.8 |
| 柜子背板 | 0.02 × 0.45 × 1.02 | 0.235, 0, 0.51 |
| 柜子左右侧板 | 各 0.45 × 0.02 × 1.02 | 0, ±0.235, 0.51 |
| 柜子底板、中板、顶板 | 各 0.45 × 0.45 × 0.02 | 0, 0, 0.01 / 0.51 / 1.01 |
| 桌面 | 0.913 × 0.913 × 0.04 | 0, 0, 0.755 |
| 桌柱 | 0.042 × 0.042 × 0.74 | 0, 0, 0.37 |
| 桌脚 | 0.56 × 0.56 × 0.04 | 0, 0, 0.02 |

地面为原点处的 100 × 100 m 平面，法向为 +Z。房间、书架、柜子、桌子和地面均为静态模型，方块和圆柱为动态模型，质量均为 1 kg。

## Harmonic 兼容性

- 将保存快照中的模型位姿写入模型定义，保留了圆柱在保存时的微小偏移和倾角。启动时从零开始计时，删除了 Classic 的 `<state>`、历史速度、加速度和力矩。照明保留原数据，初始观察视角移到了 Harmonic 的 `MinimalScene`。
- `Physics` 系统显式载入 DART，保留 1 ms 步长、目标实时因子 1 和重力 `0 0 -9.8`。碰撞和摩擦数据保留了原字段，接触和动力学效果由 Harmonic 的 DART 实现决定。
- 添加 `Physics`、`UserCommands`、`SceneBroadcaster`、`Sensors`、`Imu` 系统，渲染传感器使用 Ogre 2。
- `Gazebo/Grey` 使用原脚本的颜色值，`Gazebo/Wood` 使用原 `wood.jpg` 作为 PBR 反照率贴图。保留场景的贴图和几何，Ogre 2 的光照和阴影效果可能与 Classic 不同。
- 三张桌子共用本地 `model://chapter7_assets/meshes/cafe_table.dae`。DAE 内的贴图从相邻目录解析。运行新世界所需的模型资源均随包安装。

## 启动与验证

```bash
cd ~/ROS2_learning/CHAPTER_7/chapt7_ws
source /opt/ros/jazzy/setup.bash
colcon build --packages-select fishbot_description
source install/setup.bash
ros2 launch fishbot_description gazebo_sim.launch.py world:=chapter7_room.sdf
```

使用原有世界时指定 `world:=custom_room.sdf` 或省略参数。也可提供绝对路径，例如 `"world:=$(ros2 pkg prefix --share fishbot_description)/world/chapter7_room.sdf"`。

安装后的世界可单独检查和启动。在 WSLg 中可为 GUI 命令指定 `QT_QPA_PLATFORM=xcb`。

```bash
world="$(ros2 pkg prefix --share fishbot_description)/world/chapter7_room.sdf"
gz sdf -k "$world"
gz sim -s -r -v 4 --iterations 200 "$world"
```

用 launch 运行后，可在另一终端加载相同环境并查看模型、控制器和导航所用话题。

```bash
gz model --list
ros2 control list_controllers
ros2 topic echo /scan --once --field header
ros2 topic echo /clock --once
ros2 topic info /cmd_vel --verbose
```

已在 WSL2、ROS 2 Jazzy 和 Gazebo Harmonic 8.15.0 上验证安装后的世界。SDF 检查返回 `Valid.`，独立服务端完成 200 步，GUI 渲染出场景和贴图。包含 FishBot 的运行中观测到 15 个模型、两个控制器均为 `active`，并收到了 `/clock`、`/scan`、`/imu`、`/odom`、`/tf`、`/joint_states` 及 RGB、深度、相机信息和点云。向现有 `/cmd_vel` 发布 `geometry_msgs/msg/TwistStamped` 后，Gazebo 中的机器人沿 X 方向移动约 4.8 cm。

后续启动 SLAM Toolbox 或 Nav2 时使用仿真时间 `use_sim_time: true`，雷达数据来自 `/scan`。配置速度输出时，以 `ros2 topic info /cmd_vel --verbose` 显示的控制器订阅类型为准。本次验证覆盖场景、传感器和底盘控制。
