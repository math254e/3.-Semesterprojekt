#!/usr/bin/env python

import rclpy
from rb3_package.movement import Movement
import time
from geometry_msgs.msg import TwistStamped
from rclpy.clock import Clock
from rclpy.qos import QoSProfile


def main():
    rclpy.init()
    qos = QoSProfile(depth=10)
    node = rclpy.create_node('Robot_control')
    node.create_publisher(TwistStamped, 'cmd_vel', qos)

    move = Movement()
    move.move(0.22, 0.)
    time.sleep(1)
    move.move(0.,0.)








if __name__ == "__main__":
    main()
