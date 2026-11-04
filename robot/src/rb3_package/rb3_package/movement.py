#!/usr/bin/env python

from geometry_msgs.msg import TwistStamped
from rclpy.clock import Clock

class Movement():
    def __init__(self, pub):
        
        self.pub = pub 

    def move(self, lVel, aVel):
        twist_stamped = TwistStamped()
        twist_stamped.header.stamp = Clock().now().to_msg()
        twist_stamped.header.frame_id = ''
        twist_stamped.twist.linear.x = float(lVel)
        twist_stamped.twist.linear.y = 0.0
        twist_stamped.twist.linear.z = 0.0
        twist_stamped.twist.angular.x = 0.0
        twist_stamped.twist.angular.y = 0.0
        twist_stamped.twist.angular.z = float(aVel)
        self.pub.publish(twist_stamped)