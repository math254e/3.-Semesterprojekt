import math

class waypointTrans:
    def __init__(self, path, heading = 0.0, comCleanup = False): # path = waypoints received, heading = robot initial heading in rad, comCleanup = enable deletion of 0 degree turns and 0m movement
        self.commandList = self.translate(path,heading)

        if comCleanup == True: # Cleanup procedure
            self.cleanup()

    def getCommands(self):
        return self.commandList

    def getHeading(self, deg = False):
        if deg == True:
            return math.degrees(self.finalHeading)
        else:
            return self.finalHeading

    def cleanup(self): # Remove 0 degree turn and 0m movement from command list
        turnVal = 0
        moveVal = 0
        for i in range(len(self.commandList)):
            if self.commandList[i] == ["turn",0.0]:
                turnVal += 1
        for i in range(len(self.commandList)):
            if self.commandList[i] == ["move",0.0]:
                moveVal += 1
        for i in range(turnVal):
            self.commandList.remove(["turn",0.0])
        for i in range(moveVal):
            self.commandList.remove(["move",0.0])
    
    def normalize(self,angle):
        if (angle > math.pi) or (angle < -math.pi):
            return ((angle + math.pi) % (2 * math.pi)) - math.pi
        else:
            return angle

    def translate(self,path,heading=0):
        commandList = []
        for i in range(1,len(path)):
            dx = path[i][0]-path[i-1][0]
            dy = path[i][1]-path[i-1][1]

            dist = math.hypot(dx,dy)

            if dist == 0:
                continue  # duplicate waypoint, nothing to do

            target = math.atan2(dy,dx)
            turn = self.normalize(target-heading)

            if abs(turn) > 1e-9:
                commandList.append(["turn",math.degrees(turn)]) # negative turn = clockwise, positive turn = counter clockwise
            
            commandList.append(["move",dist]) # Each turn must be followed by a move
            heading = target
            self.finalHeading = heading
        return commandList


#path1 = [[0,0],[3,0],[1,-4],[-4,-3]]
#path2 = [[0,0],[3,0],[4,3],[-1,1]]

#print("--------PATH_1--------")
#test1 = waypointTrans(path1,0.0,True)
#print(test1.getCommands())
#print("--------PATH_2--------")
#test2 = waypointTrans(path2,0.0)
#print(test2.getCommands())

class waypointTransImp: # Chooses shortest turn
    def __init__(self, path, heading = 0.0, comCleanup = False, curve = False, factor = 25): # path = waypoints received, heading = robot initial heading in rad, comCleanup = enable deletion of 0 degree turns and 0m movement, curve = enable curved turns, factor = size of cell in grid in cm (only used for curved turn)
        self.commandList = self.translate(path,heading)

        if comCleanup == True: # Cleanup procedure
            self.cleanup()
        if curve == True: # Add curved turns
            self.curvePath(factor)

    def getCommands(self):
        return self.commandList

    def getHeading(self, deg = False):
        if deg == True:
            return math.degrees(self.finalHeading)
        else:
            return self.finalHeading

    def cleanup(self): # Remove 0 degree turn and 0m movement from command list
        turnVal = 0
        moveVal = 0
        for i in range(len(self.commandList)):
            if self.commandList[i] == ["turn",0.0]:
                turnVal += 1
        for i in range(len(self.commandList)):
            if self.commandList[i] == ["move",0.0]:
                moveVal += 1
        for i in range(turnVal):
            self.commandList.remove(["turn",0.0])
        for i in range(moveVal):
            self.commandList.remove(["move",0.0])
    
    def normalize(self,angle):
        if (abs(angle) > math.pi):
            return ((angle + math.pi) % (2 * math.pi)) - math.pi
        else:
            return angle
    
    def sign(self,val,inv = False):
        pos = 1
        neg = -1
        if inv == True:
            pos = -1
            neg = 1
        if val < 0:
            return neg
        else:
            return pos

    def translate(self,path,heading=0):
        commandList = []
        for i in range(1,len(path)):
            dx = path[i][0]-path[i-1][0]
            dy = path[i][1]-path[i-1][1]

            dist = math.hypot(dx,dy)

            if dist == 0:
                continue  # duplicate waypoint, nothing to do

            target = math.atan2(dy,dx)
            turn = self.normalize(target-heading)

            if abs(turn) > 1e-9:
                turn = math.degrees(turn)
                if abs(turn) <= 90: # Basic turn
                    commandList.append(["turn",turn]) # negative turn = clockwise, positive turn = counter clockwise
                else: # Reverse turn
                    target = math.atan2(-dy,-dx)
                    commandList.append(["turn",self.sign(turn,True)*(180-abs(turn))]) # negative turn = clockwise, positive turn = counter clockwise
                    dist = -dist # Reverse distance
            
            commandList.append(["move",dist]) # Each turn must be followed by a move
            heading = target
            self.finalHeading = heading
        return commandList

    def circArc(self,r,angle):
        return 2*math.pi*r*(angle/360)

    def curvePath(self,factor): # Change turns to distance each wheel on the robot needs to travel in the same time frame to make a curved turn
        for i in range(len(self.commandList)):
            if (self.commandList[i][0] == 'turn') and (abs(self.commandList[i][1]) <= 90) and (i > 0) and (i < (len(self.commandList)-1)): # Only target turns below 90 degrees that are neither first nor last in commnd list
                if (self.commandList[i-1][0] == 'move') and (self.commandList[i+1][0] == 'move'): # Only target turns between 2 movement commands
                    self.commandList[i][0] = 'ratio' # Update command type

                    wheelW = 2/2 # Width of wheel in cm
                    robR = 18/2-wheelW # Distance from middle of robot to middle of wheel in cm
                    robRNorm = robR/factor # Normalize to grid cell size
                    R = 1 # Normalized arc radius
                    angle = self.commandList[i][1]

                    #middleL = self.circArc(R,abs(angle)) # For reference
                    innerL = self.circArc(R-robRNorm,abs(angle))
                    outerL = self.circArc(R+robRNorm,abs(angle))

                    if angle > 0: # Left turn
                        leftL,rightL = innerL,outerL
                    else: # Right turn
                        leftL,rightL = outerL,innerL

                    self.commandList[i][1] = [leftL,rightL]

                    # Adjust straight move length
                    self.commandList[i-1][1] -= 0.5*self.sign(self.commandList[i-1][1])
                    self.commandList[i+1][1] -= 0.5*self.sign(self.commandList[i+1][1])

#path1 = [[0,0],[3,0],[1,-4],[-4,-3]]
#path2 = [[0,0],[3,3],[-1,2],[0,5]]
#path3 = [[0,0],[4,0],[4,4],[8,4]]

#print("--------PATH_1--------")
#test1 = waypointTransImp(path1,0.0)
#print(test1.getCommands())
#print("--------PATH_2--------")
#test2 = waypointTransImp(path2,0.0)
#print(test2.getCommands())
#print("--------PATH_3--------")
#test3 = waypointTransImp(path3,0.0,False,True)
#print(test3.getCommands())