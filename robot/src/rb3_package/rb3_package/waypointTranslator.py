import math
path1 = [[0,0],
        [3,0],
        [1,-4],
        [-4,-3]]
path2 = [[0,0],[3,0],[4,3],[-1,1]]

class waypointTrans:
    def __init__(self, path, heading = 0.0, del0Turn = False):
        self.commandList = self.test(path,heading)
        if del0Turn == True:
            self.commandList.remove(["turn",0.0])

    def getCommands(self):
        return self.commandList
    
    def normalize(self,angle):
        while angle > math.pi:
            angle -= 2*math.pi
        while angle <= math.pi:
            angle += 2*math.pi
        return angle

    def test(self,path,heading=0):
        commandList = []
        for i in range(1,len(path)):
            comType = None
            comSpec = None
            dx = path[i][0]-path[i-1][0]
            dy = path[i][1]-path[i-1][1]

            dist = math.hypot(dx,dy)

            if dist == 0:
                continue  # duplicate waypoint, nothing to do

            target = math.atan2(dy,dx)
            turn = self.normalize(target-heading)
            #print(turn)

            if abs(turn) > 1e-9:
                commandList.append(["turn",math.degrees(turn-2*math.pi)]) # negative turn = clockwise, positive turn = counter clockwise
            
            commandList.append(["move",dist])
            heading = target
        #print(commandList)
        return commandList

print("--------PATH_1--------")
test1 = waypointTrans(path1)
print(test1.getCommands())
print("--------PATH_2--------")
test2 = waypointTrans(path2)
print(test2.getCommands())