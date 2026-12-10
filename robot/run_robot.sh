#!/usr/bin/env bash
set -eo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

expected_branch=feature/dtmf-comparison
opencr_port=/dev/serial/by-id/usb-ROBOTIS_OpenCR_Virtual_ComPort_in_FS_Mode_FFFFFFFEFFFF-if00
current_branch="$(git branch --show-current)"

if [[ "$current_branch" != "$expected_branch" ]]; then
    printf 'Switch to %s before running this script.\n' "$expected_branch" >&2
    exit 1
fi

if [[ ! -c "$opencr_port" ]]; then
    printf 'OpenCR device missing at %s\n' "$opencr_port" >&2
    exit 1
fi

source /opt/ros/jazzy/setup.bash
source "$HOME/turtlebot3_ws/install/setup.bash"
export TURTLEBOT3_MODEL="${TURTLEBOT3_MODEL:-burger}"
export LDS_MODEL="${LDS_MODEL:-LDS-02}"

printf 'Building %s at %s\n' "$current_branch" "$(git rev-parse --short HEAD)"
colcon build --packages-select rb3_package
source install/local_setup.bash

package_prefix="$(ros2 pkg prefix rb3_package)"
if [[ "$package_prefix" != "$PWD/install/rb3_package" ]]; then
    printf 'Unexpected rb3_package install at %s\n' "$package_prefix" >&2
    exit 1
fi

exec ros2 launch rb3_package robot.launch.py "usb_port:=$opencr_port"