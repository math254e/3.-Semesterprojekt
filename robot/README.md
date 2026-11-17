## Build

From the repository root:

    source /opt/ros/humble/setup.bash
    cd robot
    rosdep install --from-paths src --ignore-src --rosdistro humble -r -y
    colcon build

## Run

In each new terminal, from the repository root:

    source /opt/ros/humble/setup.bash
    cd robot
    source install/setup.bash
    ros2 run rb3_package rb3_node
