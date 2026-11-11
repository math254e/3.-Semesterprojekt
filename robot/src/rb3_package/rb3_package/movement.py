#!/usr/bin/env python

import rclpy 
from geometry_msgs.msg import TwistStamped
from rclpy.node import Node 
import math #for the degree conversion

class movement(Node):
    def __init__(self):
        super().__init__('move')
        self.pub = self.create_publisher(TwistStamped, 'cmd_vel', 10)
        self.startTime = self.get_clock().now()
        timerPeriod = 0.1 # 10 gange i sekundet
        self.time = self.create_timer(timerPeriod, self.callback)

        self.angularSpeed = 0.3
        self.linearSpeed = 0.05

        self.commandQueue = [] 
        self.commandStartTime = self.get_clock().now()
        self.addCommand('forward', 5)
        self.addCommand('turn', 90)



    def callback(self):
        self.linearVelocity = 0.0
        self.angularVelocity = 0.0

        self.commandElapsed = (self.get_clock().now() - self.commandStartTime).nanoseconds / 1e9
         
        self.elapsedTime = (self.get_clock().now() - self.startTime).nanoseconds / 1e9
        self.get_logger().info(f'{self.elapsedTime}')

        if len(self.commandQueue) == 0:
            self.get_logger().info("queue empty")
        else:
            commandType, value = self.commandQueue[0]
            self.get_logger().info(f'{commandType}, {value}')
            if commandType == 'forward':
                duration = value / 100 / self.linearSpeed
            elif commandType == 'turn':
                duration = math.radians(value) / self.angularSpeed

            if self.commandElapsed < duration:
                if commandType =='forward':
                    self.linearVelocity = self.linearSpeed
                    self.angularVelocity = 0.0
                elif commandType == 'turn':
                    self.linearVelocity = 0.0
                    self.angularVelocity = self.angularSpeed

            else:
                self.commandQueue.pop(0)
                self.commandStartTime = self.get_clock().now()
            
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

    def addCommand(self, commandType, value): #this is using driving by passed time and not by distance, and for turning it is degrees,  
        self.commandQueue.append((commandType, value))



def main():


    rclpy.init()
    
    node = movement()
    try:
        rclpy.spin(node)
    finally:
        twistStamped = TwistStamped()
        twistStamped.twist.linear.x = 0.0
        twistStamped.twist.linear.y = 0.0
        twistStamped.twist.linear.z = 0.0

        twistStamped.twist.angular.x = 0.0
        twistStamped.twist.angular.y = 0.0
        twistStamped.twist.angular.z = 0.0

        node.pub.publish(twistStamped)
        rclpy.shutdown()

if __name__ == '__main__':
    main()
