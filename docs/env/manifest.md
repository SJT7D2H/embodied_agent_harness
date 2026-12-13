# Environment manifest v0 — Phase 0

Recorded 2026-12-14T02:25:12+08:00 on DESKTOP-R3V04NQ (WSL 2, Ubuntu 24.04.4 LTS).

## Versions

```
ROS_DISTRO=jazzy
RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
gz: Gazebo Sim, version 8.15.0
wsl: 6.18.33.2-microsoft-standard-WSL2
kernel: 6.18.33.2-microsoft-standard-WSL2
ubuntu: Ubuntu 24.04.4 LTS
nvidia (Windows driver string): 32.0.16.1088
glxinfo: OpenGL renderer string: D3D12 (NVIDIA GeForce RTX 4090 D)
ros packages installed: 484
```

## `ros2 doctor --report`

```

   NETWORK CONFIGURATION
inet         : 10.255.255.254
inet4        : ['127.0.0.1', '10.255.255.254']
inet6        : ['::1']
netmask      : 255.255.255.255
device       : lo
flags        : 73<LOOPBACK,RUNNING,UP>
mtu          : 65536
inet         : 10.175.27.173
inet4        : ['10.175.27.173']
ether        : 2c:9c:58:6e:cd:a3
inet6        : ['fe80::d357:b13c:ade:c62%eth1']
netmask      : 255.254.0.0
device       : eth1
flags        : 4163<BROADCAST,MULTICAST,RUNNING,UP>
mtu          : 1500
broadcast    : 10.175.255.255
inet         : 169.254.104.185
inet4        : ['169.254.104.185']
ether        : 34:5a:60:16:73:5b
inet6        : ['fe80::f542:5fc1:450e:4b19%eth2']
netmask      : 255.255.0.0
device       : eth2
flags        : 4163<BROADCAST,MULTICAST,RUNNING,UP>
mtu          : 1500
broadcast    : 169.254.255.255
ether        : 00:ff:cc:18:1b:a4
device       : eth0
flags        : 4098<MULTICAST,BROADCAST>
mtu          : 1500
ether        : 00:15:5d:a3:21:48
device       : loopback0
flags        : 4163<BROADCAST,MULTICAST,RUNNING,UP>
mtu          : 1500

   PACKAGE VERSIONS
ament_copyright                           : latest=0.17.5, local=0.17.5
sqlite3_vendor                            : latest=0.26.11, local=0.26.11
fastrtps_cmake_module                     : latest=3.6.4, local=3.6.4
rqt_py_console                            : latest=1.2.3, local=1.2.3
gz_gui_vendor                             : latest=0.0.6, local=0.0.5
warehouse_ros_sqlite                      : latest=1.0.9, local=1.0.9
gz_sensors_vendor                         : latest=0.0.8, local=0.0.7
joy                                       : latest=3.3.0, local=3.3.0
ament_cmake_core                          : latest=2.5.8, local=2.5.7
tcb_span                                  : latest=1.3.2, local=1.3.2
examples_rclcpp_minimal_timer             : latest=0.19.7, local=0.19.7
ros2node                                  : latest=0.32.14, local=0.32.14
ament_cmake_flake8                        : latest=0.17.5, local=0.17.5
uncrustify_vendor                         : latest=3.0.1, local=3.0.1
pal_statistics                            : latest=2.8.2, local=2.8.2
rcl_interfaces                            : latest=2.0.4, local=2.0.4
compressed_depth_image_transport          : latest=4.0.7, local=4.0.7
sensor_msgs_py                            : latest=5.3.8, local=5.3.8
gz_sim_vendor                             : latest=0.0.14, local=0.0.13
sdl2_vendor                               : latest=3.3.0, local=3.3.0
control_toolbox                           : latest=4.11.1, local=4.11.1
theora_image_transport                    : latest=4.0.7, local=4.0.7
python_cmake_module                       : latest=0.11.1, local=0.11.1
ament_cmake_target_dependencies           : latest=2.5.8, local=2.5.7
tinyxml2_vendor                           : latest=0.9.2, local=0.9.2
gz_dartsim_vendor                         : latest=0.0.3, local=0.0.3
foxglove_bridge                           : latest=3.7.0, local=3.6.3
rcl_yaml_param_parser                     : latest=9.2.12, local=9.2.11
rclcpp_components                         : latest=28.1.24, local=28.1.23
tf2_py                                    : latest=0.36.23, local=0.36.23
dwb_msgs                                  : latest=1.3.14, local=1.3.14
rosidl_cli                                : latest=4.6.11, local=4.6.10
moveit_ros_move_group                     : latest=2.12.4, local=2.12.4
rosidl_dynamic_typesupport_fastrtps       : latest=0.1.0, local=0.1.0
rcpputils                                 : latest=2.11.4, local=2.11.4
rosbag2_storage_sqlite3                   : latest=0.26.11, local=0.26.11
rosgraph_msgs                             : latest=2.0.4, local=2.0.4
examples_rclpy_minimal_publisher          : latest=0.19.7, local=0.19.7
moveit_common                             : latest=2.12.4, local=2.12.4
sdformat_urdf                             : latest=1.0.2, local=1.0.2
rmw_dds_common                            : latest=3.1.1, local=3.1.1
examples_rclcpp_minimal_client            : latest=0.19.7, local=0.19.7
std_msgs                                  : latest=5.3.8, local=5.3.8
```

## Installed ROS package list (name + version)

<details><summary>ros-jazzy packages</summary>

```
ros-jazzy-ackermann-msgs 2.0.2-6noble.20261105.054428
ros-jazzy-ackermann-steering-controller 4.43.1-1noble.20261105.142124
ros-jazzy-action-msgs 2.0.4-1noble.20261105.051812
ros-jazzy-action-tutorials-cpp 0.33.11-1noble.20261105.103212
ros-jazzy-action-tutorials-interfaces 0.33.11-1noble.20261105.052829
ros-jazzy-action-tutorials-py 0.33.11-1noble.20261105.085619
ros-jazzy-actionlib-msgs 5.3.8-1noble.20261105.054427
ros-jazzy-actuator-msgs 0.0.1-4noble.20261105.054428
ros-jazzy-ament-cmake 2.5.7-1noble.20261025.225914
ros-jazzy-ament-cmake-auto 2.5.7-1noble.20261031.120940
ros-jazzy-ament-cmake-copyright 0.17.5-1noble.20261025.230424
ros-jazzy-ament-cmake-core 2.5.7-1noble.20261024.193249
ros-jazzy-ament-cmake-cppcheck 0.17.5-1noble.20261025.230313
ros-jazzy-ament-cmake-cpplint 0.17.5-1noble.20261025.230429
ros-jazzy-ament-cmake-export-definitions 2.5.7-1noble.20261025.200000
ros-jazzy-ament-cmake-export-dependencies 2.5.7-1noble.20261025.201752
ros-jazzy-ament-cmake-export-include-directories 2.5.7-1noble.20261025.195958
ros-jazzy-ament-cmake-export-interfaces 2.5.7-1noble.20261025.201729
ros-jazzy-ament-cmake-export-libraries 2.5.7-1noble.20261025.200044
ros-jazzy-ament-cmake-export-link-flags 2.5.7-1noble.20261025.200049
ros-jazzy-ament-cmake-export-targets 2.5.7-1noble.20261025.201824
ros-jazzy-ament-cmake-flake8 0.17.5-1noble.20261025.225921
ros-jazzy-ament-cmake-gen-version-h 2.5.7-1noble.20261025.200052
ros-jazzy-ament-cmake-gmock 2.5.7-1noble.20261025.230715
ros-jazzy-ament-cmake-gtest 2.5.7-1noble.20261025.230436
ros-jazzy-ament-cmake-include-directories 2.5.7-1noble.20261025.200108
ros-jazzy-ament-cmake-libraries 2.5.7-1noble.20261025.200118
ros-jazzy-ament-cmake-lint-cmake 0.17.5-1noble.20261025.225930
ros-jazzy-ament-cmake-pep257 0.17.5-1noble.20261025.225946
ros-jazzy-ament-cmake-pytest 2.5.7-1noble.20261025.230611
ros-jazzy-ament-cmake-python 2.5.7-1noble.20261025.200156
ros-jazzy-ament-cmake-ros 0.12.2-1noble.20261031.121514
ros-jazzy-ament-cmake-target-dependencies 2.5.7-1noble.20261025.201826
ros-jazzy-ament-cmake-test 2.5.7-1noble.20261025.201953
ros-jazzy-ament-cmake-uncrustify 0.17.5-1noble.20261031.121002
ros-jazzy-ament-cmake-version 2.5.7-1noble.20261025.200158
ros-jazzy-ament-cmake-xmllint 0.17.5-1noble.20261025.225643
ros-jazzy-ament-copyright 0.17.5-1noble.20260410.105859
ros-jazzy-ament-cppcheck 0.17.5-1noble.20260410.080408
ros-jazzy-ament-cpplint 0.17.5-1noble.20260410.080348
ros-jazzy-ament-flake8 0.17.5-1noble.20260410.113507
ros-jazzy-ament-index-cpp 1.8.4-1noble.20261025.230122
ros-jazzy-ament-index-python 1.8.4-1noble.20260519.010916
ros-jazzy-ament-lint 0.17.5-1noble.20260410.080358
ros-jazzy-ament-lint-auto 0.17.5-1noble.20261025.225944
ros-jazzy-ament-lint-cmake 0.17.5-1noble.20260410.080405
ros-jazzy-ament-lint-common 0.17.5-1noble.20261031.121345
ros-jazzy-ament-package 0.16.5-1noble.20260121.174946
ros-jazzy-ament-pep257 0.17.5-1noble.20260410.113520
ros-jazzy-ament-uncrustify 0.17.5-1noble.20260410.080359
ros-jazzy-ament-xmllint 0.17.5-1noble.20260410.113521
ros-jazzy-angles 1.16.1-1noble.20261025.230138
ros-jazzy-backward-ros 1.0.8-1noble.20260225.051215
ros-jazzy-behaviortree-cpp 4.11.0-1noble.20261109.015207
ros-jazzy-bond 4.2.0-1noble.20261105.054459
ros-jazzy-bondcpp 4.2.0-1noble.20261105.091739
ros-jazzy-builtin-interfaces 2.0.4-1noble.20261104.171803
ros-jazzy-chomp-motion-planner 2.12.4-1noble.20261105.164056
ros-jazzy-class-loader 2.7.1-1noble.20261031.122417
ros-jazzy-common-interfaces 5.3.8-1noble.20261105.063420
ros-jazzy-composition 0.33.11-1noble.20261105.092656
ros-jazzy-composition-interfaces 2.0.4-1noble.20261105.054016
ros-jazzy-compressed-depth-image-transport 4.0.7-1noble.20261105.115010
ros-jazzy-compressed-image-transport 4.0.7-1noble.20261105.115017
ros-jazzy-console-bridge-vendor 1.7.2-1noble.20260603.150411
ros-jazzy-control-msgs 5.11.0-1noble.20261105.065814
ros-jazzy-control-toolbox 4.11.1-1noble.20261105.110503
ros-jazzy-controller-interface 4.50.0-1noble.20261105.135745
ros-jazzy-controller-manager 4.50.0-1noble.20261105.140731
ros-jazzy-controller-manager-msgs 4.50.0-1noble.20261105.054735
ros-jazzy-costmap-queue 1.3.14-1noble.20261106.080908
ros-jazzy-cv-bridge 4.1.0-1noble.20261105.092050
ros-jazzy-cyclonedds 0.10.5-1noble.20260225.142613
ros-jazzy-demo-nodes-cpp 0.33.11-1noble.20261105.092654
ros-jazzy-demo-nodes-cpp-native 0.33.11-1noble.20261105.093346
ros-jazzy-demo-nodes-py 0.33.11-1noble.20261105.085713
ros-jazzy-depthimage-to-laserscan 2.5.1-3noble.20261105.094045
ros-jazzy-desktop 0.11.0-1noble.20261105.164848
ros-jazzy-diagnostic-msgs 5.3.8-1noble.20261105.060146
ros-jazzy-diagnostic-updater 4.2.7-1noble.20261105.090716
ros-jazzy-diff-drive-controller 4.43.1-1noble.20261105.141205
ros-jazzy-domain-coordinator 0.12.2-1noble.20260911.044440
ros-jazzy-dummy-map-server 0.33.11-1noble.20261105.092251
ros-jazzy-dummy-robot-bringup 0.33.11-1noble.20261105.114431
ros-jazzy-dummy-sensors 0.33.11-1noble.20261105.092021
ros-jazzy-dwb-core 1.3.14-1noble.20261109.090517
ros-jazzy-dwb-critics 1.3.14-1noble.20261109.091629
ros-jazzy-dwb-msgs 1.3.14-1noble.20261105.062001
ros-jazzy-dwb-plugins 1.3.14-1noble.20261109.091633
ros-jazzy-effort-controllers 4.43.1-1noble.20261105.145612
ros-jazzy-eigen-stl-containers 1.1.0-1noble.20260225.233822
ros-jazzy-eigen3-cmake-module 0.3.1-1noble.20260603.150413
ros-jazzy-example-interfaces 0.12.1-1noble.20261105.053151
ros-jazzy-examples-rclcpp-minimal-action-client 0.19.7-1noble.20261105.103254
ros-jazzy-examples-rclcpp-minimal-action-server 0.19.7-1noble.20261105.103320
ros-jazzy-examples-rclcpp-minimal-client 0.19.7-1noble.20261105.090139
ros-jazzy-examples-rclcpp-minimal-composition 0.19.7-1noble.20261105.093416
ros-jazzy-examples-rclcpp-minimal-publisher 0.19.7-1noble.20261105.090726
ros-jazzy-examples-rclcpp-minimal-service 0.19.7-1noble.20261105.090206
ros-jazzy-examples-rclcpp-minimal-subscriber 0.19.7-1noble.20261105.093417
ros-jazzy-examples-rclcpp-minimal-timer 0.19.7-1noble.20261105.102704
ros-jazzy-examples-rclcpp-multithreaded-executor 0.19.7-1noble.20261105.090728
ros-jazzy-examples-rclpy-executors 0.19.7-1noble.20261105.091122
ros-jazzy-examples-rclpy-minimal-action-client 0.19.7-1noble.20261105.101610
ros-jazzy-examples-rclpy-minimal-action-server 0.19.7-1noble.20261105.085732
ros-jazzy-examples-rclpy-minimal-client 0.19.7-1noble.20261105.085742
ros-jazzy-examples-rclpy-minimal-publisher 0.19.7-1noble.20261105.091149
ros-jazzy-examples-rclpy-minimal-service 0.19.7-1noble.20261105.090227
ros-jazzy-examples-rclpy-minimal-subscriber 0.19.7-1noble.20261105.091150
ros-jazzy-fastcdr 2.2.8-1noble.20260901.205404
ros-jazzy-fastrtps 2.14.7-1noble.20260911.035053
ros-jazzy-fastrtps-cmake-module 3.6.4-1noble.20260603.150331
ros-jazzy-filters 2.2.2-1noble.20261105.102704
ros-jazzy-foonathan-memory-vendor 1.3.1-3noble.20260225.055155
ros-jazzy-force-torque-sensor-broadcaster 4.43.1-1noble.20261105.141326
ros-jazzy-forward-command-controller 4.43.1-1noble.20261105.140920
ros-jazzy-foxglove-bridge 3.6.3-1noble.20261105.114855
ros-jazzy-generate-parameter-library 0.7.7-1noble.20261105.103719
ros-jazzy-generate-parameter-library-py 0.7.7-1noble.20261006.141408
ros-jazzy-geographic-msgs 1.0.6-2noble.20261105.060458
ros-jazzy-geometric-shapes 2.3.4-1noble.20261105.085843
ros-jazzy-geometry-msgs 5.3.8-1noble.20261105.055127
ros-jazzy-geometry2 0.36.23-1noble.20261105.112046
ros-jazzy-gmock-vendor 1.14.9000-2noble.20260225.143751
ros-jazzy-google-benchmark-vendor 0.5.1-1noble.20260225.055256
ros-jazzy-gps-msgs 3.1.1-1noble.20261105.055133
ros-jazzy-gripper-controllers 4.43.1-1noble.20261105.143357
ros-jazzy-gtest-vendor 1.14.9000-2noble.20260225.055309
ros-jazzy-gz-cmake-vendor 0.0.12-1noble.20261025.230435
ros-jazzy-gz-common-vendor 0.0.10-1noble.20261031.120939
ros-jazzy-gz-dartsim-vendor 0.0.3-1noble.20260225.232143
ros-jazzy-gz-fuel-tools-vendor 0.0.6-1noble.20261031.123122
ros-jazzy-gz-gui-vendor 0.0.5-1noble.20261031.124008
ros-jazzy-gz-math-vendor 0.0.11-1noble.20261025.231053
ros-jazzy-gz-msgs-vendor 0.0.8-1noble.20261031.121010
ros-jazzy-gz-ogre-next-vendor 0.0.5-1noble.20260225.232146
ros-jazzy-gz-physics-vendor 0.0.10-1noble.20261031.122410
ros-jazzy-gz-plugin-vendor 0.0.5-1noble.20261025.231105
ros-jazzy-gz-rendering-vendor 0.0.8-1noble.20261031.121817
ros-jazzy-gz-ros2-control 1.2.20-1noble.20261105.145510
ros-jazzy-gz-ros2-control-demos 1.2.20-1noble.20261105.150728
ros-jazzy-gz-sensors-vendor 0.0.7-1noble.20261031.124010
ros-jazzy-gz-sim-vendor 0.0.13-1noble.20261031.125555
ros-jazzy-gz-tools-vendor 0.0.8-1noble.20261025.230735
ros-jazzy-gz-transport-vendor 0.0.9-1noble.20261031.122401
ros-jazzy-gz-utils-vendor 0.0.5-1noble.20261025.230754
ros-jazzy-hardware-interface 4.50.0-1noble.20261105.130006
ros-jazzy-iceoryx-binding-c 2.0.6-1noble.20260225.140829
ros-jazzy-iceoryx-hoofs 2.0.6-1noble.20260225.055330
ros-jazzy-iceoryx-posh 2.0.6-1noble.20260225.135341
ros-jazzy-image-geometry 4.1.0-1noble.20261105.070217
ros-jazzy-image-tools 0.33.11-1noble.20261105.093415
ros-jazzy-image-transport 5.1.8-1noble.20261105.094051
ros-jazzy-image-transport-plugins 4.0.7-1noble.20261105.120750
ros-jazzy-imu-sensor-broadcaster 4.43.1-1noble.20261105.142803
ros-jazzy-interactive-markers 2.5.5-1noble.20261105.105736
ros-jazzy-intra-process-demo 0.33.11-1noble.20261105.090756
ros-jazzy-joint-limits 4.50.0-1noble.20261105.103758
ros-jazzy-joint-state-broadcaster 4.43.1-1noble.20261105.142814
ros-jazzy-joint-state-publisher 2.4.3-1noble.20261105.091206
ros-jazzy-joint-state-publisher-gui 2.4.3-1noble.20261105.101643
ros-jazzy-joint-trajectory-controller 4.43.1-1noble.20261105.142658
ros-jazzy-joy 3.3.0-3noble.20261105.094108
ros-jazzy-kdl-parser 2.11.0-3noble.20261031.123449
ros-jazzy-keyboard-handler 0.3.2-1noble.20260225.235108
ros-jazzy-laser-geometry 2.7.2-1noble.20261105.092219
ros-jazzy-launch 3.4.13-1noble.20261025.200209
ros-jazzy-launch-param-builder 0.1.1-4noble.20261105.101707
ros-jazzy-launch-ros 0.26.13-1noble.20261105.085658
ros-jazzy-launch-testing 3.4.13-1noble.20261025.202303
ros-jazzy-launch-testing-ament-cmake 3.4.13-1noble.20261031.121005
ros-jazzy-launch-testing-ros 0.26.13-1noble.20261105.101710
ros-jazzy-launch-xml 3.4.13-1noble.20261025.201942
ros-jazzy-launch-yaml 3.4.13-1noble.20261025.202007
ros-jazzy-libcurl-vendor 3.4.4-1noble.20260225.235243
ros-jazzy-liblz4-vendor 0.26.11-1noble.20260603.150356
ros-jazzy-libstatistics-collector 1.7.4-1noble.20261105.084333
ros-jazzy-libyaml-vendor 1.6.4-2noble.20260603.150356
ros-jazzy-lifecycle 0.33.11-1noble.20261105.090304
ros-jazzy-lifecycle-msgs 2.0.4-1noble.20261105.053320
ros-jazzy-logging-demo 0.33.11-1noble.20261105.092348
ros-jazzy-map-msgs 2.4.1-2noble.20261105.061819
ros-jazzy-marine-acoustic-msgs 2.1.0-2noble.20261105.060320
ros-jazzy-mcap-vendor 0.26.11-1noble.20260603.151024
ros-jazzy-mecanum-drive-controller 4.43.1-1noble.20261105.140524
ros-jazzy-message-filters 4.11.18-1noble.20261105.090818
ros-jazzy-moveit 2.12.4-1noble.20261105.193356
ros-jazzy-moveit-common 2.12.4-1noble.20260225.235600
ros-jazzy-moveit-configs-utils 2.12.4-1noble.20261105.125911
ros-jazzy-moveit-core 2.12.4-1noble.20261105.161755
ros-jazzy-moveit-kinematics 2.12.4-1noble.20261105.175232
ros-jazzy-moveit-msgs 2.6.0-1noble.20261105.081954
ros-jazzy-moveit-planners 2.12.4-1noble.20261105.183341
ros-jazzy-moveit-planners-chomp 2.12.4-1noble.20261105.164803
ros-jazzy-moveit-planners-ompl 2.12.4-1noble.20261105.174055
ros-jazzy-moveit-planners-stomp 2.12.4-1noble.20261105.164102
ros-jazzy-moveit-plugins 2.12.4-1noble.20261105.165729
ros-jazzy-moveit-ros 2.12.4-1noble.20261105.184708
ros-jazzy-moveit-ros-benchmarks 2.12.4-1noble.20261105.175228
ros-jazzy-moveit-ros-move-group 2.12.4-1noble.20261105.180211
ros-jazzy-moveit-ros-occupancy-map-monitor 2.12.4-1noble.20261105.164119
ros-jazzy-moveit-ros-planning 2.12.4-1noble.20261105.170938
ros-jazzy-moveit-ros-planning-interface 2.12.4-1noble.20261105.181631
ros-jazzy-moveit-ros-robot-interaction 2.12.4-1noble.20261105.175228
ros-jazzy-moveit-ros-visualization 2.12.4-1noble.20261105.182456
ros-jazzy-moveit-ros-warehouse 2.12.4-1noble.20261105.174113
ros-jazzy-moveit-servo 2.12.4-1noble.20261105.184638
ros-jazzy-moveit-setup-app-plugins 2.12.4-1noble.20261105.190635
ros-jazzy-moveit-setup-assistant 2.12.4-1noble.20261105.191953
ros-jazzy-moveit-setup-controllers 2.12.4-1noble.20261105.190657
ros-jazzy-moveit-setup-core-plugins 2.12.4-1noble.20261105.190650
ros-jazzy-moveit-setup-framework 2.12.4-1noble.20261105.184946
ros-jazzy-moveit-setup-srdf-plugins 2.12.4-1noble.20261105.190042
ros-jazzy-moveit-simple-controller-manager 2.12.4-1noble.20261105.164103
ros-jazzy-nav-2d-msgs 1.3.14-1noble.20261105.060810
ros-jazzy-nav-2d-utils 1.3.14-1noble.20261105.140932
ros-jazzy-nav-msgs 5.3.8-1noble.20261105.060954
ros-jazzy-nav2-amcl 1.3.14-1noble.20261105.140844
ros-jazzy-nav2-behavior-tree 1.3.14-1noble.20261109.020950
ros-jazzy-nav2-behaviors 1.3.14-1noble.20261109.090519
ros-jazzy-nav2-bringup 1.3.14-1noble.20261109.092855
ros-jazzy-nav2-bt-navigator 1.3.14-1noble.20261109.090516
ros-jazzy-nav2-collision-monitor 1.3.14-1noble.20261105.142218
ros-jazzy-nav2-common 1.3.14-1noble.20261105.101726
ros-jazzy-nav2-constrained-smoother 1.3.14-1noble.20261109.090535
ros-jazzy-nav2-controller 1.3.14-1noble.20261109.090518
ros-jazzy-nav2-core 1.3.14-1noble.20261109.090217
ros-jazzy-nav2-costmap-2d 1.3.14-1noble.20261105.140901
ros-jazzy-nav2-dwb-controller 1.3.14-1noble.20261109.092119
ros-jazzy-nav2-graceful-controller 1.3.14-1noble.20261109.090533
ros-jazzy-nav2-lifecycle-manager 1.3.14-1noble.20261105.140635
ros-jazzy-nav2-loopback-sim 1.3.14-1noble.20261105.142503
ros-jazzy-nav2-map-server 1.3.14-1noble.20261105.140934
ros-jazzy-nav2-minimal-tb3-sim 1.0.1-1noble.20261105.143350
ros-jazzy-nav2-minimal-tb4-description 1.0.1-1noble.20261105.114929
ros-jazzy-nav2-minimal-tb4-sim 1.0.1-1noble.20261105.143340
ros-jazzy-nav2-mppi-controller 1.3.14-1noble.20261109.090517
ros-jazzy-nav2-msgs 1.3.14-1noble.20261105.125517
ros-jazzy-nav2-navfn-planner 1.3.14-1noble.20261109.090519
ros-jazzy-nav2-planner 1.3.14-1noble.20261109.090519
ros-jazzy-nav2-regulated-pure-pursuit-controller 1.3.14-1noble.20261109.090520
ros-jazzy-nav2-rotation-shim-controller 1.3.14-1noble.20261109.091635
ros-jazzy-nav2-route 1.3.14-1noble.20261109.090519
ros-jazzy-nav2-rviz-plugins 1.3.14-1noble.20261109.091659
ros-jazzy-nav2-simple-commander 1.3.14-1noble.20261105.135701
ros-jazzy-nav2-smac-planner 1.3.14-1noble.20261109.090634
ros-jazzy-nav2-smoother 1.3.14-1noble.20261109.090654
ros-jazzy-nav2-theta-star-planner 1.3.14-1noble.20261109.090656
ros-jazzy-nav2-util 1.3.14-1noble.20261105.140119
ros-jazzy-nav2-velocity-smoother 1.3.14-1noble.20261105.142444
ros-jazzy-nav2-voxel-grid 1.3.14-1noble.20261105.102752
ros-jazzy-nav2-waypoint-follower 1.3.14-1noble.20261109.090703
ros-jazzy-navigation2 1.3.14-1noble.20261109.092756
ros-jazzy-object-recognition-msgs 2.0.0-5noble.20261105.065831
ros-jazzy-octomap-msgs 2.0.1-1noble.20261105.060509
ros-jazzy-ompl 1.7.0-2noble.20260225.055751
ros-jazzy-opennav-docking 1.3.14-1noble.20261109.091645
ros-jazzy-opennav-docking-bt 1.3.14-1noble.20261109.090714
ros-jazzy-opennav-docking-core 1.3.14-1noble.20261105.150107
ros-jazzy-orocos-kdl-vendor 0.5.2-1noble.20260603.150813
ros-jazzy-osqp-vendor 0.2.0-4noble.20260226.000013
ros-jazzy-osrf-pycommon 2.1.7-1noble.20260225.055811
ros-jazzy-pal-statistics 2.8.2-1noble.20261105.091426
ros-jazzy-pal-statistics-msgs 2.8.2-1noble.20261105.054408
ros-jazzy-parameter-traits 0.7.7-1noble.20261105.103430
ros-jazzy-pcl-conversions 2.6.5-1noble.20261105.091206
ros-jazzy-pcl-msgs 1.0.0-9noble.20261105.061709
ros-jazzy-pendulum-control 0.33.11-1noble.20261105.091401
ros-jazzy-pendulum-msgs 0.33.11-1noble.20261105.053359
ros-jazzy-pilz-industrial-motion-planner 2.12.4-1noble.20261105.181926
ros-jazzy-pluginlib 5.4.6-1noble.20261031.122708
ros-jazzy-point-cloud-transport 4.0.10-1noble.20261105.094227
ros-jazzy-pose-broadcaster 4.43.1-1noble.20261105.141444
ros-jazzy-position-controllers 4.43.1-1noble.20261105.145637
ros-jazzy-pybind11-vendor 3.1.3-1noble.20260226.000033
ros-jazzy-python-cmake-module 0.11.1-2noble.20260226.000327
ros-jazzy-python-orocos-kdl-vendor 0.5.2-1noble.20260603.151028
ros-jazzy-python-qt-binding 2.2.2-1noble.20260226.000339
ros-jazzy-qt-dotgraph 2.7.6-1noble.20260330.190755
ros-jazzy-qt-gui 2.7.6-1noble.20260519.011141
ros-jazzy-qt-gui-cpp 2.7.6-1noble.20261031.123115
ros-jazzy-qt-gui-py-common 2.7.6-1noble.20260519.011126
ros-jazzy-quality-of-service-demo-cpp 0.33.11-1noble.20261105.092650
ros-jazzy-quality-of-service-demo-py 0.33.11-1noble.20261105.091310
ros-jazzy-random-numbers 2.0.5-1noble.20260617.135141
ros-jazzy-rcl 9.2.11-1noble.20261105.083913
ros-jazzy-rcl-action 9.2.11-1noble.20261105.084244
ros-jazzy-rcl-interfaces 2.0.4-1noble.20261105.053447
ros-jazzy-rcl-lifecycle 9.2.11-1noble.20261105.084252
ros-jazzy-rcl-logging-interface 3.1.1-1noble.20261031.122133
ros-jazzy-rcl-logging-spdlog 3.1.1-1noble.20261031.122410
ros-jazzy-rcl-yaml-param-parser 9.2.11-1noble.20261104.170930
ros-jazzy-rclcpp 28.1.23-1noble.20261105.084818
ros-jazzy-rclcpp-action 28.1.23-1noble.20261105.102757
ros-jazzy-rclcpp-components 28.1.23-1noble.20261105.091748
ros-jazzy-rclcpp-lifecycle 28.1.23-1noble.20261105.085939
ros-jazzy-rclpy 7.1.13-1noble.20261105.084753
ros-jazzy-rcpputils 2.11.4-1noble.20261031.122131
ros-jazzy-rcutils 6.7.7-1noble.20261031.121858
ros-jazzy-realtime-tools 3.14.1-1noble.20261105.103417
ros-jazzy-resource-retriever 3.4.4-1noble.20261031.121912
ros-jazzy-rmw 7.3.4-1noble.20261104.092047
ros-jazzy-rmw-cyclonedds-cpp 2.2.4-1noble.20261105.063358
ros-jazzy-rmw-dds-common 3.1.1-1noble.20261105.053553
ros-jazzy-rmw-fastrtps-cpp 8.4.5-1noble.20261105.065411
ros-jazzy-rmw-fastrtps-shared-cpp 8.4.5-1noble.20261105.063410
ros-jazzy-rmw-implementation 2.15.7-1noble.20261105.083506
ros-jazzy-rmw-implementation-cmake 7.3.4-1noble.20261031.121243
ros-jazzy-robot-localization 3.8.4-1noble.20261105.105419
ros-jazzy-robot-state-publisher 3.3.4-1noble.20261105.103958
ros-jazzy-ros-base 0.11.0-1noble.20261105.164630
ros-jazzy-ros-core 0.11.0-1noble.20261105.150350
ros-jazzy-ros-environment 4.2.1-1noble.20260225.043405
ros-jazzy-ros-gz 1.0.25-1noble.20261105.155008
ros-jazzy-ros-gz-bridge 1.0.25-1noble.20261105.093704
ros-jazzy-ros-gz-image 1.0.25-1noble.20261105.100212
ros-jazzy-ros-gz-interfaces 1.0.25-1noble.20261105.060808
ros-jazzy-ros-gz-sim 1.0.25-1noble.20261105.125630
ros-jazzy-ros-gz-sim-demos 1.0.25-1noble.20261105.154053
ros-jazzy-ros-workspace 1.0.3-7noble.20260224.191628
ros-jazzy-ros2-control-cmake 0.4.0-1noble.20261025.230630
ros-jazzy-ros2-controllers-test-nodes 4.43.1-1noble.20261105.091325
ros-jazzy-ros2action 0.32.14-1noble.20261105.102221
ros-jazzy-ros2bag 0.26.11-1noble.20261105.163929
ros-jazzy-ros2cli 0.32.14-1noble.20261105.101733
ros-jazzy-ros2cli-common-extensions 0.3.1-1noble.20261105.150105
ros-jazzy-ros2component 0.32.14-1noble.20261105.125612
ros-jazzy-ros2controlcli 4.50.0-1noble.20261105.141421
ros-jazzy-ros2doctor 0.32.14-1noble.20261105.101947
ros-jazzy-ros2interface 0.32.14-1noble.20261105.102042
ros-jazzy-ros2launch 0.26.13-1noble.20261105.125738
ros-jazzy-ros2lifecycle 0.32.14-1noble.20261105.102617
ros-jazzy-ros2multicast 0.32.14-1noble.20261105.125423
ros-jazzy-ros2node 0.32.14-1noble.20261105.102417
ros-jazzy-ros2param 0.32.14-1noble.20261105.102627
ros-jazzy-ros2pkg 0.32.14-1noble.20261105.125438
ros-jazzy-ros2plugin 5.4.6-1noble.20261105.125802
ros-jazzy-ros2run 0.32.14-1noble.20261105.125759
ros-jazzy-ros2service 0.32.14-1noble.20261105.102404
ros-jazzy-ros2topic 0.32.14-1noble.20261105.102241
ros-jazzy-rosbag2 0.26.11-1noble.20261105.164454
ros-jazzy-rosbag2-compression 0.26.11-1noble.20261105.125924
ros-jazzy-rosbag2-compression-zstd 0.26.11-1noble.20261105.162045
ros-jazzy-rosbag2-cpp 0.26.11-1noble.20261105.103444
ros-jazzy-rosbag2-interfaces 0.26.11-1noble.20261105.053651
ros-jazzy-rosbag2-py 0.26.11-1noble.20261105.145218
ros-jazzy-rosbag2-storage 0.26.11-1noble.20261105.103038
ros-jazzy-rosbag2-storage-default-plugins 0.26.11-1noble.20261105.162013
ros-jazzy-rosbag2-storage-mcap 0.26.11-1noble.20261105.125916
ros-jazzy-rosbag2-storage-sqlite3 0.26.11-1noble.20261105.125937
ros-jazzy-rosbag2-transport 0.26.11-1noble.20261105.140846
ros-jazzy-rosgraph-msgs 2.0.4-1noble.20261105.054006
ros-jazzy-rosidl-adapter 4.6.10-1noble.20261103.144927
ros-jazzy-rosidl-cli 4.6.10-1noble.20261103.144109
ros-jazzy-rosidl-cmake 4.6.10-1noble.20261103.204039
ros-jazzy-rosidl-core-generators 0.2.1-1noble.20261104.171153
ros-jazzy-rosidl-core-runtime 0.2.1-1noble.20261104.171211
ros-jazzy-rosidl-default-generators 1.6.1-1noble.20261105.052201
ros-jazzy-rosidl-default-runtime 1.6.1-1noble.20261105.052217
ros-jazzy-rosidl-dynamic-typesupport 0.1.2-3noble.20261104.091531
ros-jazzy-rosidl-dynamic-typesupport-fastrtps 0.1.0-3noble.20261104.091828
ros-jazzy-rosidl-generator-c 4.6.10-1noble.20261104.081142
ros-jazzy-rosidl-generator-cpp 4.6.10-1noble.20261104.091921
ros-jazzy-rosidl-generator-py 0.22.2-1noble.20261104.170349
ros-jazzy-rosidl-generator-rs 0.5.0-1noble.20261104.092037
ros-jazzy-rosidl-generator-type-description 4.6.10-1noble.20261103.162049
ros-jazzy-rosidl-parser 4.6.10-1noble.20261103.145923
ros-jazzy-rosidl-pycommon 4.6.10-1noble.20261103.161734
ros-jazzy-rosidl-runtime-c 4.6.10-1noble.20261104.081319
ros-jazzy-rosidl-runtime-cpp 4.6.10-1noble.20261104.091418
ros-jazzy-rosidl-runtime-py 0.13.3-1noble.20261103.162053
ros-jazzy-rosidl-typesupport-c 3.2.3-1noble.20261104.091547
ros-jazzy-rosidl-typesupport-cpp 3.2.3-1noble.20261104.170227
ros-jazzy-rosidl-typesupport-fastrtps-c 3.6.4-1noble.20261104.170915
ros-jazzy-rosidl-typesupport-fastrtps-cpp 3.6.4-1noble.20261104.170319
ros-jazzy-rosidl-typesupport-interface 4.6.10-1noble.20261104.080519
ros-jazzy-rosidl-typesupport-introspection-c 4.6.10-1noble.20261104.091111
ros-jazzy-rosidl-typesupport-introspection-cpp 4.6.10-1noble.20261104.092402
ros-jazzy-rosx-introspection 2.3.0-1noble.20261105.114435
ros-jazzy-rpyutils 0.4.2-1noble.20260225.142204
ros-jazzy-rqt-action 2.2.1-1noble.20261105.151031
ros-jazzy-rqt-bag 1.5.6-1noble.20261105.145912
ros-jazzy-rqt-bag-plugins 1.5.6-1noble.20261105.164632
ros-jazzy-rqt-common-plugins 1.2.0-4noble.20261105.164757
ros-jazzy-rqt-console 2.2.2-1noble.20261105.140530
ros-jazzy-rqt-graph 1.5.6-1noble.20261105.151049
ros-jazzy-rqt-gui 1.6.4-1noble.20261105.101724
ros-jazzy-rqt-gui-cpp 1.6.4-1noble.20261105.103039
ros-jazzy-rqt-gui-py 1.6.4-1noble.20261105.125541
ros-jazzy-rqt-image-view 1.3.0-2noble.20261105.103701
ros-jazzy-rqt-msg 1.5.3-1noble.20261105.145319
ros-jazzy-rqt-plot 1.4.5-1noble.20261105.141055
ros-jazzy-rqt-publisher 1.7.3-1noble.20261105.145422
ros-jazzy-rqt-py-common 1.6.4-1noble.20261105.101733
ros-jazzy-rqt-py-console 1.2.3-1noble.20261105.145451
ros-jazzy-rqt-reconfigure 1.6.4-1noble.20261105.145406
ros-jazzy-rqt-service-caller 1.2.2-1noble.20261105.152429
ros-jazzy-rqt-shell 1.2.3-1noble.20261105.152407
ros-jazzy-rqt-srv 1.2.3-1noble.20261105.151046
ros-jazzy-rqt-topic 1.7.5-1noble.20261105.145229
ros-jazzy-rsl 1.3.0-1noble.20261105.103048
ros-jazzy-rttest 0.17.1-3noble.20260225.225641
ros-jazzy-ruckig 0.9.2-5noble.20260225.142307
ros-jazzy-rviz-assimp-vendor 14.1.24-1noble.20260911.033744
ros-jazzy-rviz-common 14.1.24-1noble.20261105.104010
ros-jazzy-rviz-default-plugins 14.1.24-1noble.20261105.110836
ros-jazzy-rviz-ogre-vendor 14.1.24-1noble.20260911.033743
ros-jazzy-rviz-rendering 14.1.24-1noble.20261031.122134
ros-jazzy-rviz2 14.1.24-1noble.20261105.153247
ros-jazzy-sdformat-urdf 1.0.2-1noble.20261031.123456
ros-jazzy-sdformat-vendor 0.0.14-1noble.20261031.120928
ros-jazzy-sdl2-vendor 3.3.0-3noble.20260225.225708
ros-jazzy-sensor-msgs 5.3.8-1noble.20261105.060814
ros-jazzy-sensor-msgs-py 5.3.8-1noble.20261105.063444
ros-jazzy-service-msgs 2.0.4-1noble.20261104.172346
ros-jazzy-shape-msgs 5.3.8-1noble.20261105.060831
ros-jazzy-simulation-interfaces 1.5.1-1noble.20261105.055737
ros-jazzy-slam-toolbox 2.8.5-1noble.20261105.115130
ros-jazzy-smclib 4.2.0-1noble.20261025.230251
ros-jazzy-spdlog-vendor 1.6.2-1noble.20260603.150612
ros-jazzy-sqlite3-vendor 0.26.11-1noble.20260603.150654
ros-jazzy-srdfdom 2.0.7-1noble.20261105.125559
ros-jazzy-sros2 0.13.6-1noble.20261105.102428
ros-jazzy-sros2-cmake 0.13.6-1noble.20261105.125454
ros-jazzy-statistics-msgs 2.0.4-1noble.20261105.053737
ros-jazzy-std-msgs 5.3.8-1noble.20261105.053803
ros-jazzy-std-srvs 5.3.8-1noble.20261105.053807
ros-jazzy-steering-controllers-library 4.43.1-1noble.20261105.140821
ros-jazzy-stereo-msgs 5.3.8-1noble.20261105.061719
ros-jazzy-stomp 0.1.2-4noble.20260825.010421
ros-jazzy-tango-icons-vendor 0.3.1-1noble.20260225.230515
ros-jazzy-tcb-span 1.3.2-1noble.20260618.160922
ros-jazzy-teleop-twist-joy 2.6.5-1noble.20261105.115428
ros-jazzy-teleop-twist-keyboard 2.4.1-1noble.20261105.090256
ros-jazzy-tf-transformations 1.1.1-1noble.20260225.142630
ros-jazzy-tf2 0.36.23-1noble.20261105.065623
ros-jazzy-tf2-bullet 0.36.23-1noble.20261105.105004
ros-jazzy-tf2-eigen 0.36.23-1noble.20261105.104956
ros-jazzy-tf2-eigen-kdl 0.36.23-1noble.20261105.083803
ros-jazzy-tf2-geometry-msgs 0.36.23-1noble.20261105.105021
ros-jazzy-tf2-kdl 0.36.23-1noble.20261105.105217
ros-jazzy-tf2-msgs 0.36.23-1noble.20261105.060904
ros-jazzy-tf2-py 0.36.23-1noble.20261105.091749
ros-jazzy-tf2-ros 0.36.23-1noble.20261105.103321
ros-jazzy-tf2-ros-py 0.36.23-1noble.20261105.092016
ros-jazzy-tf2-sensor-msgs 0.36.23-1noble.20261105.104423
ros-jazzy-tf2-tools 0.36.23-1noble.20261105.092155
ros-jazzy-theora-image-transport 4.0.7-1noble.20261105.115751
ros-jazzy-tinyxml2-vendor 0.9.2-1noble.20260225.230621
ros-jazzy-tl-expected 1.3.2-1noble.20260618.160931
ros-jazzy-tlsf 0.9.1-2noble.20261031.120940
ros-jazzy-tlsf-cpp 0.17.1-3noble.20261105.091056
ros-jazzy-topic-monitor 0.33.11-1noble.20261105.091249
ros-jazzy-tracetools 8.2.6-1noble.20261031.121956
ros-jazzy-trajectory-msgs 5.3.8-1noble.20261105.060952
ros-jazzy-tricycle-controller 4.43.1-1noble.20261105.140831
ros-jazzy-turtlesim 1.8.4-1noble.20261105.103213
ros-jazzy-twist-mux 4.5.0-1noble.20261105.114808
ros-jazzy-twist-mux-msgs 3.0.1-3noble.20261105.052623
ros-jazzy-type-description-interfaces 2.0.4-1noble.20261105.051836
ros-jazzy-uncrustify-vendor 3.0.1-1noble.20260225.230730
ros-jazzy-unique-identifier-msgs 2.5.1-1noble.20261104.171806
ros-jazzy-ur-client-library 2.17.0-1noble.20261103.134007
ros-jazzy-ur-controllers 3.10.0-1noble.20261105.143205
ros-jazzy-ur-dashboard-msgs 3.10.0-1noble.20261105.052627
ros-jazzy-ur-description 3.6.1-1noble.20261105.154413
ros-jazzy-ur-moveit-config 3.10.0-1noble.20261105.185908
ros-jazzy-ur-msgs 2.7.0-1noble.20261105.081955
ros-jazzy-ur-robot-driver 3.10.0-1noble.20261105.154649
ros-jazzy-ur-simulation-gz 2.6.0-1noble.20261109.200532
ros-jazzy-urdf 2.10.1-2noble.20261031.123217
ros-jazzy-urdf-parser-plugin 2.10.1-2noble.20261031.122018
ros-jazzy-urdfdom 4.0.2-1noble.20260603.151654
ros-jazzy-urdfdom-headers 1.1.3-1noble.20260603.150728
ros-jazzy-urdfdom-py 1.2.1-3noble.20261105.102253
ros-jazzy-velocity-controllers 4.43.1-1noble.20261105.145707
ros-jazzy-vision-msgs 4.1.1-3noble.20261105.061031
ros-jazzy-visualization-msgs 5.3.8-1noble.20261105.062110
ros-jazzy-warehouse-ros 2.0.9-1noble.20261105.110122
ros-jazzy-warehouse-ros-sqlite 1.0.9-1noble.20261105.114204
ros-jazzy-xacro 2.1.1-1noble.20261025.230251
ros-jazzy-yaml-cpp-vendor 9.0.1-1noble.20260225.230938
ros-jazzy-zstd-image-transport 4.0.7-1noble.20261105.115915
ros-jazzy-zstd-vendor 0.26.11-1noble.20260603.150731
```

</details>
