#!/usr/bin/env python

import rclpy 
from geometry_msgs.msg import TwistStamped
from rclpy.node import Node 

class movement(Node):
    def __init__(self):
        super().__init__('move')
        self.pub = self.create_publisher(TwistStamped, 'cmd_vel', 10)