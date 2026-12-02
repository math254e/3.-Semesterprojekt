#!/usr/bin/env python

import rclpy 
from geometry_msgs.msg import TwistStamped
from rclpy.node import Node 
import math #for the degree conversion
import time
from rclpy.signals import SignalHandlerOptions 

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

        self.grid_cell_size = 0.25 #meter per grid unit

        self.currentX = 0.0
        self.currentY = 0.0
        self.startXCoord = 0.0
        self.startYCoord = 0.0

        self.currentHeading = 0.0

        self.grid_size = 0.25 # meter

        self.currentYaw = 0.0
        self.currentYawRate = 0.0
        self.odomUpdatedAt = None


        self.lastWayPoint = None
        self.pathPoints = []

        timerPeriod = 0.1 # 10 gange i sekundet
        self.time = self.node.create_timer(timerPeriod, self.callback)

        self.lastLogTime = self.node.get_clock().now() # adding loggin time so logging doesnt spam terminal
        self.logInterval = 1.0 #seconds between every log print

        self.angularSpeed = 1.5 #max speed -> 2.84
        self.turnGain = 2.0  # angular speed per radian of remaining error
        self.minTurnSpeed = 0.15  # rad/s
        self.turnTolerance = math.radians(2.0)
        self.turnSettleRate = math.radians(5.0)  # rad/s
        self.turnSettleTime = 0.3  # seconds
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
                    self.commandActive = True

                distanceTravelled = math.sqrt((self.currentX - self.startXCoord)**2 + (self.currentY - self.startYCoord)**2)
                targetDistance = abs(value) / 100 

                movementNotFinished = distanceTravelled < targetDistance
                if movementNotFinished:
                    self.linearVelocity = math.copysign(self.linearSpeed, value)

            elif commandType == 'turn':
                if not self.commandActive:
                    self.previousYaw = self.currentYaw
                    self.turnedYaw = 0.0
                    self.turnSettledSince = None
                    self.commandActive = True

                self.turnedYaw += self.normalizeAngle(self.currentYaw - self.previousYaw)
                self.previousYaw = self.currentYaw

                turnError = math.radians(value) - self.turnedYaw
                withinTolerance = abs(turnError) <= self.turnTolerance
                movementNotFinished = True

                if withinTolerance and abs(self.currentYawRate) <= self.turnSettleRate:
                    if self.turnSettledSince is None:
                        self.turnSettledSince = self.odomUpdatedAt
                    # Measure settling using odometry updates so stale yaw cannot finish a turn.
                    settledTime = (self.odomUpdatedAt - self.turnSettledSince).nanoseconds / 1e9
                    movementNotFinished = settledTime < self.turnSettleTime
                else:
                    self.turnSettledSince = None

                if not withinTolerance:
                    speed = min(self.angularSpeed, max(self.minTurnSpeed, self.turnGain * abs(turnError)))
                    self.angularVelocity = math.copysign(speed, turnError)

                if not movementNotFinished:
                    self.node.get_logger().info(
                        f'Turn complete: target {value:+.1f} deg, '
                        f'odometry {math.degrees(self.turnedYaw):+.1f} deg'
                    )

            if not movementNotFinished:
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

    def addCommand(self, commandType, value): #this is using driving by passed time and not by distance, and for turning it is degrees,  
        if not self.commandQueue:
            self.commandStartTime = self.node.get_clock().now()
        self.commandQueue.append((commandType, value))

    def odomCallBack(self, msg):
        self.currentX = msg.pose.pose.position.x
        self.currentY = msg.pose.pose.position.y

        q = msg.pose.pose.orientation
        self.currentYaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
        self.currentYawRate = msg.twist.twist.angular.z
        self.odomUpdatedAt = self.node.get_clock().now()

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


    def setHeading(self, degrees):
        self.currentHeading = math.radians(degrees) / 10

    def addWaypoint(self, x, y):
        if self.lastWayPoint == None:
            self.lastWayPoint = (x, y)
            return   
        dx = x - self.lastWayPoint[0]
        dy = y - self.lastWayPoint[1]
        dist = math.hypot(dx, dy)
        dist_meters = dist * self.grid_size

        if dist == 0:
            return

        target = math.atan2(dy, dx)
        turn = self.normalizeAngle(target - self.currentHeading)

        if abs(turn) > 1e-9:
            self.addCommand('turn', math.degrees(turn))

        self.addCommand('forward', dist_meters * 100)
    
        self.currentHeading = target
        self.lastWayPoint = (x, y)



    def _drainRouteQueue(self):
        while True:
            try:
                item = self.route_queue.get_nowait()
            except Empty:
                break

            kind, value = item
            if kind == 'direction':
                self.setHeading(value)
            elif kind == 'waypoint':
                self.pathPoints.append(value)
            elif kind == "end":
                self.lastWayPoint = None
                for x,y in self.pathPoints:
                    self.addWaypoint(x,y)
                self.pathPoints.clear()

    def normalizeAngle(self, angle):
        angle_norm = ((angle + math.pi) % (2 * math.pi)) - math.pi
        return angle_norm 
