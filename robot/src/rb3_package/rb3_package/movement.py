#!/usr/bin/env python

import rclpy 
from geometry_msgs.msg import TwistStamped
from rclpy.node import Node 
import math #for the degree conversion
import time
from rclpy.signals import SignalHandlerOptions 
from .waypointTranslator import waypointTransImp

from nav_msgs.msg import Odometry #odometry or /odom is used so the robot knows its coordinates

from queue import Empty


class movement:
    def __init__(self, node, route_queue):
        self.node = node
        self.route_queue = route_queue
        self.pub = self.node.create_publisher(TwistStamped, 'cmd_vel', 10)
        self.odomSub = self.node.create_subscription(Odometry, 'odom', self.odomCallBack, 10) #odometry subscription 
        self.startTime = self.node.get_clock().now()

        self.odomReceived = False 
        self.commandActive = False 

        self.grid_cell_size = (0.2321 - 0.0225) * 1.07 #meter per grid unit

        self.currentX = 0.0
        self.currentY = 0.0
        self.startXCoord = 0.0
        self.startYCoord = 0.0

        self.currentHeading = 0.0

        self.currentYaw = 0.0 #meant for turn odom
        self.startYaw = 0.0  #meant for correctDrift()


        self.lastWayPoint = None
        self.pathPoints = []

        timerPeriod = 0.05 # 10 gange i sekundet
        self.time = self.node.create_timer(timerPeriod, self.callback)

        self.lastLogTime = self.node.get_clock().now() # adding loggin time so logging doesnt spam terminal
        self.logInterval = 1.0 #seconds between every log print

        self.angularSpeed = 2.5 #max speed -> 2.84
        self.linearSpeed = 0.1 #max speed -> 0.22

        self.commandQueue = [] 
        self.commandStartTime = self.node.get_clock().now()


    def callback(self):
        self.linearVelocity = 0.0
        self.angularVelocity = 0.0

        if not self.odomReceived:
            return 

        self._drainRouteQueue()
#        self.routeComplete()

        self.commandElapsed = (self.node.get_clock().now() - self.commandStartTime).nanoseconds / 1e9
         
        self.elapsedTime = (self.node.get_clock().now() - self.startTime).nanoseconds / 1e9
#        self.throttledLog(f'{self.elapsedTime}')

        if len(self.commandQueue) == 0:
            self.throttledLog("queue empty")
        else:
            commandType, value = self.commandQueue[0]
#            self.throttledLog(f'{commandType}, {value}')
            if commandType == 'forward':

                if not self.commandActive:
                    self.startXCoord = self.currentX
                    self.startYCoord = self.currentY
                    self.startYaw = self.currentYaw
                    self.commandActive = True

                distanceTravelled = math.sqrt((self.currentX - self.startXCoord)**2 + (self.currentY - self.startYCoord)**2)
                targetDistance = abs(value) / 100 

                movementNotFinished = distanceTravelled < targetDistance

            elif commandType == 'turn':
                if not self.commandActive:
                        self.previousYaw = self.currentYaw
                        self.turnedYaw = 0.0
                        self.commandActive = True

                self.turnedYaw += self.normalizeAngle(self.currentYaw - self.previousYaw)
                self.previousYaw = self.currentYaw

                targetTurn = math.radians(value)
                progress = self.turnedYaw if targetTurn >= 0 else -self.turnedYaw
                movementNotFinished = progress < abs(targetTurn)-0.02

                #turned = self.normalizeAngle(self.currentYaw - self.startYaw)

                #movementNotFinished = abs(turned) < abs(targetTurn)

            if movementNotFinished:
                if commandType =='forward':
                    if value > 0:
                        self.linearVelocity = self.linearSpeed
                        self.correctDrift()
                        
                    elif value < 0:
                        #For self alaigning when drifting while driving straight
                        self.linearVelocity = -self.linearSpeed
                        self.correctDrift()
                        
                elif commandType == 'turn':
                    self.linearVelocity = 0.0
                    if value > 0:
                        self.angularVelocity = self.angularSpeed* max(1-(max(0,progress)/abs(targetTurn)),0.03)
                    elif value < 0:
                        self.angularVelocity = -self.angularSpeed* max(1-(max(0,progress)/abs(targetTurn)),0.03)

            else:
                self.commandQueue.pop(0)
                self.commandStartTime = self.node.get_clock().now()
                self.startXCoord = self.currentX
                self.startYCoord = self.currentY

                self.commandActive = False
            
        twistStamped = TwistStamped()
        twistStamped.header.stamp = self.node.get_clock().now().to_msg()
        twistStamped.header.frame_id = ''
       
        twistStamped.twist.linear.x = self.linearVelocity
        twistStamped.twist.linear.y = 0.0
        twistStamped.twist.linear.z = 0.0

        twistStamped.twist.angular.x = 0.0
        twistStamped.twist.angular.y = 0.0
        twistStamped.twist.angular.z = self.angularVelocity

        self.pub.publish(twistStamped)

    def correctDrift(self) -> None:
        heading_error = self.normalizeAngle(self.startYaw - self.currentYaw)
        self.angularVelocity = max(-0.5, min(0.5, 3.0 * heading_error))
        

    def addCommand(self, commandType, value): #this is using driving by passed time and not by distance, and for turning it is degrees,  
        if not self.commandQueue:
            self.commandStartTime = self.node.get_clock().now()
        self.commandQueue.append((commandType, value))

    def odomCallBack(self, msg):
        self.currentX = msg.pose.pose.position.x
        self.currentY = msg.pose.pose.position.y

        q = msg.pose.pose.orientation
        self.currentYaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))

        self.odomReceived = True
        self.throttledLog(f'current pos x: {self.currentX}, current pos y: {self.currentY}')


    def throttledLog(self, message):
        now = self.node.get_clock().now()
        elapsed = (now - self.lastLogTime).nanoseconds / 1e9
        if elapsed >= self.logInterval:
            self.node.get_logger().info(message)
            self.lastLogTime = now
    
    def stop(self):
        self.time.cancel()

        twistStamped = TwistStamped()
        twistStamped.twist.linear.x = 0.0
        twistStamped.twist.linear.y = 0.0
        twistStamped.twist.linear.z = 0.0
        twistStamped.twist.angular.x = 0.0
        twistStamped.twist.angular.y = 0.0
        twistStamped.twist.angular.z = 0.0
        
        self.pub.publish(twistStamped)




    def _drainRouteQueue(self):
        while True:
            try:
                item = self.route_queue.get_nowait()
            except Empty:
                break

            kind, value = item
            if kind == 'direction':
                self.currentHeading = value / 10
            elif kind == 'waypoint':
                self.pathPoints.append(value)
            elif kind == "end":
                self.buildRoute()
    
    def buildRoute(self):
        if len(self.pathPoints) >= 2:
            translator = waypointTransImp(self.pathPoints, self.currentHeading, comCleanup=False, curve=False)

            # Move to target cell
            for cmdType, value in translator.getCommands():
                if cmdType == 'turn':
                    if abs(value) > 1e-6:
                        self.addCommand('turn', value)
                elif cmdType == 'move':
                    if abs(value) > 1e-9:
                        self.addCommand('forward', value * self.grid_cell_size * 100)
                
            # Return home
            for cmdType, value in translator.returnPath():
                if cmdType == 'turn':
                    if abs(value) > 1e-6:
                        self.addCommand('turn', value)
                elif cmdType == 'move':
                    if abs(value) > 1e-9:
                        self.addCommand('forward', value * self.grid_cell_size * 100)
        self.pathPoints.clear()
        

    def normalizeAngle(self, angle):
        angle_norm = ((angle + math.pi) % (2 * math.pi)) - math.pi
        return angle_norm 
