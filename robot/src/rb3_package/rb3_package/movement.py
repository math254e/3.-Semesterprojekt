#!/usr/bin/env python

import rclpy 
from geometry_msgs.msg import TwistStamped
from rclpy.node import Node 

class movement(Node):
    def __init__(self):
        super().__init__('move')
        self.pub = self.create_publisher(TwistStamped, 'cmd_vel', 10)
        self.startTime = self.get_clock().now()
        timerPeriod = 0.1 # 10 gange i sekundet
        self.time = self.create_timer(timerPeriod, self.callback)

        self.linearVelocity = 0.0
        self.angularVelocity = 0.0

        self.commandQueue = [] 
        self.addCommand('forward',0.05)
        self.addCommand('turn', 0.01)

    def callback(self):
        self.elapsedTime = (self.get_clock().now() - self.startTime).nanoseconds / 1e9
        self.get_logger().info(f'{self.elapsedTime}')

        

        twistStamped = TwistStamped()
        twistStamped.header.stamp = self.get_clock().now().to_msg()
        twistStamped.header.frame_id = ''
        twistStamped.twist.linear.x = self.linearVelocity
        twistStamped.twist.linear.y = 0.0
        twistStamped.twist.linear.z = 0.0

        twistStamped.twist.angular.x = 0.0
        twistStamped.twist.angular.y = 0.0
        twistStamped.twist.angular.z = self.angularVelocity

        self.pub.publish(twistStamped)

    def addCommand(self, commandType, value):
        self.commandQueue.append((commandType,value))



def main():


    rclpy.init()
    
    node = movement()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()
