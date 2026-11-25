import math

class waypointTrans:
    def __init__(self, path, heading = 0.0, comCleanup = False): # path = waypoints received, heading = robot initial heading in rad, comCleanup = enable deletion of 0 degree turns and 0m movement
        self.commandList = self.translate(path,heading)

        if comCleanup == True: # Cleanup procedure
            self.cleanup()

    def getCommands(self):
        return self.commandList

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
        while angle > math.pi:
            angle -= 2*math.pi
        while angle <= math.pi:
            angle += 2*math.pi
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
                commandList.append(["turn",math.degrees(turn-2*math.pi)]) # negative turn = clockwise, positive turn = counter clockwise
            
            commandList.append(["move",dist]) # Each turn must be followed by a move
            heading = target
        return commandList


#path1 = [[0,0],[3,0],[1,-4],[-4,-3]]
#path2 = [[0,0],[3,0],[4,3],[-1,1]]

#print("--------PATH_1--------")
#test1 = waypointTrans(path1,0.0)
#print(test1.getCommands())
#print("--------PATH_2--------")
#test2 = waypointTrans(path2,0.0)
#print(test2.getCommands())

class waypointTransImp: # Chooses shortest turn
    def __init__(self, path, heading = 0.0, comCleanup = False): # path = waypoints received, heading = robot initial heading in rad, comCleanup = enable deletion of 0 degree turns and 0m movement
        self.commandList = self.translate(path,heading)

        if comCleanup == True: # Cleanup procedure
            self.cleanup()

    def getCommands(self):
        return self.commandList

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
        while angle > math.pi:
            angle -= 2*math.pi
        while angle <= math.pi:
            angle += 2*math.pi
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
                turn = math.degrees(turn-2*math.pi)
                if abs(turn) < 90: # Basic turn
                    commandList.append(["turn",turn]) # negative turn = clockwise, positive turn = counter clockwise
                else: # Reverse turn
                    target = math.atan2(-dy,-dx)
                    commandList.append(["turn",self.sign(turn,True)*(180-abs(turn))]) # negative turn = clockwise, positive turn = counter clockwise
                    dist = -dist # Reverse distance
            
            commandList.append(["move",dist]) # Each turn must be followed by a move
            heading = target
        return commandList

#path1 = [[0,0],[3,0],[1,-4],[-4,-3]]
#path2 = [[0,0],[3,3],[-1,2],[0,5]]

#print("--------PATH_1--------")
#test1 = waypointTransImp(path1,0.0)
#print(test1.getCommands())
#print("--------PATH_2--------")
#test2 = waypointTransImp(path2,0.0)
#print(test2.getCommands())