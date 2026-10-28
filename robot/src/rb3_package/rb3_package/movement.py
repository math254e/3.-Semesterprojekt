#!/usr/bin/env python

from geometry_msgs.msg import TwistStamped
import rclpy
from rclpy.clock import Clock
from rclpy.qos import QoSProfile

class Movement():
    def __init__(self):
        rclpy.init()
        qos = QoSProfile(depth=10)
        node = rclpy.create_node('teleop_keyboard')
        self.pub = node.create_publisher(TwistStamped, 'cmd_vel', qos)

    def move(self, lVel, aVel):
        twist_stamped = TwistStamped()
        twist_stamped.header.stamp = Clock().now().to_msg()
        twist_stamped.header.frame_id = ''
        twist_stamped.twist.linear.x = lVel
        twist_stamped.twist.linear.y = 0.0
        twist_stamped.twist.linear.z = 0.0
        twist_stamped.twist.angular.x = 0.0
        twist_stamped.twist.angular.y = 0.0
        twist_stamped.twist.angular.z = aVel
        self.pub.publish(twist_stamped)