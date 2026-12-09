import math
from fractions import Fraction
class GridPath:
    def __init__(self,x,y,start,end,obs = None,factr=1): # x = max x-value, y = max y-value, start = start coordinate, end = end coordinate, obs = list of obstacle coordinates, factr = grid size
        self.factor = factr
        self.nx = x//self.factor +1
        self.ny = y//self.factor +1

        # Normalize input coordinates
        self.startPoint = start
        for i in range(len(self.startPoint)):
            self.startPoint[i] = self.startPoint[i]//self.factor
        self.endPoint = end
        for i in range(len(self.endPoint)):
            self.endPoint[i] = self.endPoint[i]//self.factor
        self.obstacles = obs
        if self.obstacles != None:
            for i in range(len(self.obstacles)):
                for j in range(len(self.obstacles[i])):
                    self.obstacles[i][j] = self.obstacles[i][j]//self.factor

        # Setup grid
        self.moves = [[1,0],[-1,0],[0,1],[0,-1]]
        self.found = False
        self.grid = self.setupGrid()

        # Setup path
        self.parent = self.aStarSearch()
        self.path = [None]
        if self.found != True:
            print("No path found")
        else:
            self.path = self.reconstructPath()
            self.path = self.shortenPath(self.path)
            print("Path found")
        
        #self.printMat(self.path)

    def getPath(self):
        return self.path

    def shortenPath(self,path): # Removes intermediate nodes
        pathPoint = path[0]
        newPath = []
        case = 0
        for i in range(len(path)-1):
            if (((abs(path[i][0] - path[i+1][0]) == 0) and (abs(path[i][1] - path[i+1][1]) != 0))): # Change in y
                if case != 1:
                    newPath.append(pathPoint)
                    case = 1
                pathPoint = path[i+1]
            elif (((abs(path[i][1] - path[i+1][1]) == 0) and (abs(path[i][0] - path[i+1][0]) != 0))): # Change in x
                if case != 2:
                    newPath.append(pathPoint)
                    case = 2
                pathPoint = path[i+1]
        newPath.append(pathPoint) # Add end point
        return newPath

    def makeGrid(self,val=0):
        xLine = []
        for i in range(self.nx): # Create x line
            xLine.append(val)
        yLine = []
        for i in range(self.ny): # Add an x line to each y line
            yLine.append(xLine.copy())
        return yLine

    def setupGrid(self):
        grid = self.makeGrid(0)
        if self.obstacles != None:
            for i in range(len(self.obstacles)): # Insert obstacles
                grid[self.obstacles[i][1]][self.obstacles[i][0]] = 1

        # Check for start/end collision
        if grid[self.startPoint[1]][self.startPoint[0]] == 1:
            raise ValueError("Start point on obstacle")
        if grid[self.endPoint[1]][self.endPoint[0]] == 1:
            raise ValueError("End point on obstacle")
        
        return grid

    def printMat(self,mat):
        for x,y in enumerate(mat):
            print(f"{x} ; {y}")

    def manHeu(self,a,b): # Manhattan heuristic (in units of path cost)
        return (abs(a-self.endPoint[0]) + abs(b-self.endPoint[1]))*self.factor # Estimated cost from position to end point

    def isAny(self,mat,val,inverse = False):
        for i in range(len(mat)): # create x line
            for j in range(len(mat[i])): # add an x line to each y line
                if inverse == False:
                    if mat[i][j] == val:
                        return True
                elif inverse == True:
                    if mat[i][j] != val:
                        return True
        return False

    def getLowIdx(self,mat):
        lowCoord = [0,0]
        lowVal = mat[0][0]
        for i in range(len(mat)):
            for j in range(len(mat[i])):
                if mat[i][j] < lowVal:
                    lowVal = mat[i][j]
                    lowCoord = [i,j]
        return lowCoord

    def aStarSearch(self):
        inf = float('inf')
        g = self.makeGrid(inf) # Cost from start to a given position
        f = self.makeGrid(inf)
        openSpot = self.makeGrid(0)
        closedSpot = self.makeGrid(0)
        parent = self.makeGrid(None)

        g[self.startPoint[1]][self.startPoint[0]] = 0 # Set cost from start to start
        f[self.startPoint[1]][self.startPoint[0]] = self.manHeu(self.startPoint[0],self.startPoint[1]) # Set estimated total path length
        openSpot[self.startPoint[1]][self.startPoint[0]] = 1 # Define start node as open

        while (self.isAny(openSpot,0,True)): #any(any(row) for row in openSpot):
            fMasked = f.copy()
            for i in range(len(fMasked)): # Set all closed values to f=inf
                for j in range(len(fMasked[i])):
                    if openSpot[i][j] == 0:
                        fMasked[i][j] = inf
            
            # Get idx for lowest masked f
            lowestValCoord = self.getLowIdx(fMasked)
            cx = lowestValCoord[1]
            cy = lowestValCoord[0]

            # Check for completion
            if ((cx==self.endPoint[0]) and (cy==self.endPoint[1])):
                self.found = True
                break

            # Close node
            openSpot[cy][cx] = 0
            closedSpot[cy][cx] = 1
            
            # Estimate neighbors
            for i in range(len(self.moves)):
                nxI = cx + self.moves[i][0]
                nyI = cy + self.moves[i][1]

                if ((nxI < 0) or (nxI >= self.nx) or (nyI < 0) or (nyI >= self.ny)): # Check for out of bounds
                    continue
                elif ((self.grid[nyI][nxI] == 1) or (closedSpot[nyI][nxI]) == 1): # Check for collision
                    continue

                # Calculate cheapest route
                tentative = g[cy][cx] + self.factor
                if tentative < g[nyI][nxI]:
                    g[nyI][nxI] = tentative
                    f[nyI][nxI] = tentative + self.manHeu(nxI,nyI)
                    parent[nyI][nxI] = [cx,cy]
                    openSpot[nyI][nxI] = 1
        
        return parent

    def reconstructPath(self):
        path = [self.endPoint.copy()]
        while self.startPoint != path[-1]:
            path.append(self.parent[path[-1][1]][path[-1][0]])
        path.reverse()
        for i in range(len(path)):
            for j in range(len(path[i])):
                path[i][j] = path[i][j]*self.factor
        return path

                


# Test Cases
#t1 = GridPath(4,5,[2,5],[2,0],[[3,0],[1,2],[2,2],[4,2],[0,3],[2,4],[3,4]],1) # Basic test
#t1.printMat(t1.getPath())
#t2 = GridPath(100, 125, [50, 125], [50, 0],[[75, 0], [25, 50], [50, 50], [100, 50], [0, 75], [50, 100], [75, 100]], 25) # with factor=25
#t2.printMat(t2.getPath())
#t3 = GridPath(4,5,[2,5],[2,0],[[3,0],[1,2],[2,2],[4,2],[0,3],[2,4],[3,4],[3,2]],1) # No path
#t3.printMat(t3.getPath())
#t4 = GridPath(4,5,[2,5],[2,0]) # No obstacles
#t4.printMat(t4.getPath())
#t5 = GridPath(5,6,[2,6],[2,0],[[3,0],[1,2],[2,2],[4,2],[0,3],[2,4],[3,4],[3,2]],1) # Expand grid area
#t5.printMat(t5.getPath())
#t6 = GridPath(4,5,[2,5],[2,0],[[1,0],[2,1],[3,1],[3,2],[1,3],[2,4],[3,4],[4,4]],1) # Path requires going backwards
#t6.printMat(t6.getPath())
#t7 = GridPath(3,3,[2,2],[2,2],[[1,0]],1) # Start = end
#t7.printMat(t7.getPath())

# g 0 0
# 1 1 0
# 0 0 0
# 0 1 1
# 0 0 s
#test1 = GridPath(2,4, [2,0], [0,4],[[1,1],[2,1],[0,3],[1,3]])
#test1.printMat(test1.getPath())

# g 1 s
# 0 1 0
# 0 1 0
# 0 1 0
# 0 0 0
#test2 = GridPath(2,4, [2,4], [0,4],[[1,4],[1,3],[1,2],[1,1]])
#test2.printMat(test2.getPath())

# 0 0 0
# 0 1 g
# 0 1 0
# 0 1 0
# 0 s 0
#test3 = GridPath(2,4, [1,0], [2,3],[[1,3],[1,2],[1,1]])
#test3.printMat(test3.getPath())


# USE THIS CLASS IDEALLY
class Deg45Path:
    def __init__(self,x,y,start,end,obs = None,factr=1,cornerCut=False): # x = max x-value, y = max y-value, start = start coordinate, end = end coordinate, obs = list of obstacle coordinates, factr = grid size, corcnerCut = enable diagonal movement
        self.factor = factr
        self.nx = x//self.factor +1
        self.ny = y//self.factor +1

        self.cornerCut = cornerCut

        # Normalize input coordinates
        self.startPoint = start
        for i in range(len(self.startPoint)):
            self.startPoint[i] = self.startPoint[i]//self.factor
        self.endPoint = end
        for i in range(len(self.endPoint)):
            self.endPoint[i] = self.endPoint[i]//self.factor
        self.obstacles = obs
        if self.obstacles != None:
            for i in range(len(self.obstacles)):
                for j in range(len(self.obstacles[i])):
                    self.obstacles[i][j] = self.obstacles[i][j]//self.factor

        # Setup grid
        m = round(math.sqrt(2))
        self.moves = [[1,0],[-1,0],[0,1],[0,-1],[m,m],[-m,m],[m,-m],[-m,-m]]
        self.found = False
        self.grid = self.setupGrid()

        # Setup path
        self.parent = self.aStarSearch()
        self.path = [None]
        if self.found != True:
            print("No path found")
        else:
            self.path = self.reconstructPath()
            self.path = self.shortenPath(self.path)
            print("Path found")
        
        #self.printMat(self.path)

    def getPath(self):
        return self.path

    def shortenPath(self,path): # Removes intermediate nodes
        pathPoint = path[0]
        newPath = []
        case = 0
        for i in range(len(path)-1):
            if (((abs(path[i][0] - path[i+1][0]) == 0) and (abs(path[i][1] - path[i+1][1]) != 0))): # Change in y
                if case != 1:
                    print(case)
                    newPath.append(pathPoint)
                    case = 1
                pathPoint = path[i+1]
            elif (((abs(path[i][1] - path[i+1][1]) == 0) and (abs(path[i][0] - path[i+1][0]) != 0))): # Change in x
                if case != 2:
                    print(case)
                    newPath.append(pathPoint)
                    case = 2
                pathPoint = path[i+1]
            elif (((path[i][1] - path[i+1][1] < 0) and (path[i][0] - path[i+1][0] < 0)) or ((path[i][1] - path[i+1][1] > 0) and (path[i][0] - path[i+1][0] > 0))): # / shaped change
                if case != 3:
                    print(case)
                    newPath.append(pathPoint)
                    case = 3
                pathPoint = path[i+1]
            elif (((path[i][1] - path[i+1][1] < 0) and (path[i][0] - path[i+1][0] > 0)) or ((path[i][1] - path[i+1][1] > 0) and (path[i][0] - path[i+1][0] < 0))): # \ shaped change
                if case != 4:
                    print(case)
                    newPath.append(pathPoint)
                    case = 4
                pathPoint = path[i+1]
        newPath.append(pathPoint) # Add end point
        return newPath

    def makeGrid(self,val=0):
        xLine = []
        for i in range(self.nx): # Create x line
            xLine.append(val)
        yLine = []
        for i in range(self.ny): # Add an x line to each y line
            yLine.append(xLine.copy())
        return yLine

    def setupGrid(self):
        grid = self.makeGrid(0)
        if self.obstacles != None:
            for i in range(len(self.obstacles)): # Insert obstacles
                grid[self.obstacles[i][1]][self.obstacles[i][0]] = 1

        # Check for start/end collision
        if grid[self.startPoint[1]][self.startPoint[0]] == 1:
            raise ValueError("Start point on obstacle")
        if grid[self.endPoint[1]][self.endPoint[0]] == 1:
            raise ValueError("End point on obstacle")
        
        return grid

    def printMat(self,mat):
        for x,y in enumerate(mat):
            print(f"{x} ; {y}")

    def diagDist(self,a,b): # Diagonal diastance (in units of path cost)
        m = math
        dx = abs(a-self.endPoint[0])
        dy = abs(b-self.endPoint[1])
        return ((dx + dy)*self.factor + (m.sqrt(self.factor)-2*self.factor) * min(dx,dy)) # Estimated cost from position to end point

    def isAny(self,mat,val,inverse = False):
        for i in range(len(mat)): # create x line
            for j in range(len(mat[i])): # add an x line to each y line
                if inverse == False:
                    if mat[i][j] == val:
                        return True
                elif inverse == True:
                    if mat[i][j] != val:
                        return True
        return False

    def getLowIdx(self,mat):
        lowCoord = [0,0]
        lowVal = mat[0][0]
        for i in range(len(mat)):
            for j in range(len(mat[i])):
                if mat[i][j] < lowVal:
                    lowVal = mat[i][j]
                    lowCoord = [i,j]
        return lowCoord

    def aStarSearch(self):
        inf = float('inf')
        g = self.makeGrid(inf) # Cost from start to a given position
        f = self.makeGrid(inf)
        openSpot = self.makeGrid(0)
        closedSpot = self.makeGrid(0)
        parent = self.makeGrid(None)

        g[self.startPoint[1]][self.startPoint[0]] = 0 # Set cost from start to start
        f[self.startPoint[1]][self.startPoint[0]] = self.diagDist(self.startPoint[0],self.startPoint[1]) # Set estimated total path length
        openSpot[self.startPoint[1]][self.startPoint[0]] = 1 # Define start node as open

        while (self.isAny(openSpot,0,True)): #any(any(row) for row in openSpot):
            fMasked = f.copy()
            for i in range(len(fMasked)): # Set all closed values to f=inf
                for j in range(len(fMasked[i])):
                    if openSpot[i][j] == 0:
                        fMasked[i][j] = inf
            
            # Get idx for lowest masked f
            lowestValCoord = self.getLowIdx(fMasked)
            cx = lowestValCoord[1]
            cy = lowestValCoord[0]

            # Check for completion
            if ((cx==self.endPoint[0]) and (cy==self.endPoint[1])):
                self.found = True
                break

            # Close node
            openSpot[cy][cx] = 0
            closedSpot[cy][cx] = 1
            
            # Estimate neighbors
            for i in range(len(self.moves)):
                nxI = cx + self.moves[i][0]
                nyI = cy + self.moves[i][1]

                if ((nxI < 0) or (nxI >= self.nx) or (nyI < 0) or (nyI >= self.ny)): # Check for out of bounds
                    continue
                elif ((self.grid[nyI][nxI] == 1) or (closedSpot[nyI][nxI]) == 1): # Check for collision
                    continue

                # Avoid squeezing diagonally between obstacles
                if ((self.moves[i][0] != 0) and (self.moves[i][1] != 0) and not (self.cornerCut)):
                    if ((self.grid[cy][nxI] == 1) or (self.grid[nyI][cx] == 1)):
                        continue

                # Calculate cheapest route
                tentative = g[cy][cx] + self.factor
                if tentative < g[nyI][nxI]:
                    g[nyI][nxI] = tentative
                    f[nyI][nxI] = tentative + self.diagDist(nxI,nyI)
                    parent[nyI][nxI] = [cx,cy]
                    openSpot[nyI][nxI] = 1
        
        return parent

    def reconstructPath(self):
        path = [self.endPoint.copy()]
        while self.startPoint != path[-1]:
            path.append(self.parent[path[-1][1]][path[-1][0]])
        path.reverse()
        for i in range(len(path)):
            for j in range(len(path[i])):
                path[i][j] = path[i][j]*self.factor
        return path

# g 1 s
# 0 1 0
# 0 1 0
# 0 1 0
# 0 0 0
#test21 = Deg45Path(2,4, [2,4], [0,4],[[1,4],[1,3],[1,2],[1,1]],1,True)
#test21.printMat(test21.getPath())


# DO NOT USE THIS CLASS; USE DegTurnPath2 INSTEAD
class DegTurnPath:
    def __init__(self,x,y,start,end,obs = None,turnDeg=90,factr=1,clc=0.5,cornerCut = False, maxStep=6,angTol=None): # x = max x-value, y = max y-value, start = start coordinate, end = end coordinate, obs = list of obstacle coordinates, factr = grid size, clc = clearance, cornerCut = enable diagonal movement, maxStep = max steps additionally shortened, angTol = turn tolerance
        self.factor = factr
        self.nx = x//self.factor +1
        self.ny = y//self.factor +1
        self.dDeg = turnDeg
        #self.dRad = turnDeg*math.pi/180
        self.clearance = clc
        self.cornerCut = cornerCut
        self.maxStep = maxStep
        if angTol != None:
            self.angTol = angTol
        else:
            self.angTol = turnDeg/10

        # Normalize input coordinates
        self.startPoint = start
        for i in range(len(self.startPoint)):
            self.startPoint[i] = self.startPoint[i]//self.factor
        self.endPoint = end
        for i in range(len(self.endPoint)):
            self.endPoint[i] = self.endPoint[i]//self.factor
        self.obstacles = obs
        if self.obstacles != None:
            for i in range(len(self.obstacles)):
                for j in range(len(self.obstacles[i])):
                    self.obstacles[i][j] = self.obstacles[i][j]//self.factor

        # Setup moves
        self.moves = []
        for i in range(round((360)/self.dDeg)): # Generate movement options
            dRad = self.degToRad(i*self.dDeg)
            x = math.cos(dRad)
            y = math.sin(dRad)
            m = max(abs(x),abs(y))
            mv = [self.roundCustom(x/m),self.roundCustom(y/m)]
            if mv not in self.moves:
                self.moves.append(mv)

        self.moveAngles = []
        self.moveCells = []
        for i in range(len(self.moves)):
            self.moveAngles.append(math.degrees(math.atan2(self.moves[i][1],self.moves[i][0]))%360)
            self.moveCells.append(self.segmentCells(self.moves[i][0],self.moves[i][1]))
        #self.printMat(self.moveCells)

        # Setup grid
        self.found = False
        self.cost = None
        self.grid = self.setupGrid()

        # Setup path
        self.parent = self.aStarSearch()
        self.path = [None]
        if self.found != True:
            print("No path found")
        else:
            self.path = self.reconstructPath()
            self.path = self.shortenPath(self.path)
            print("Path found")
        
        #self.printMat(self.path)
    
    def sign(self,val):
        if val<0:
            return -1
        else:
            return 1

    def roundCustom(self, val):
        return int(math.copysign(math.floor(abs(val)+0.5),val))

    def degToRad(self, deg):
        return deg*math.pi/180

    def angDiff(self,a,b):
        return abs((a-b+180)%360+180)

    def getPath(self):
        return self.path

    def segmentCells(self,dx,dy):
        crossed =[]
        touched = []
        D = (2*dx,2*dy)
        for i in range(min(0,dx),max(0,dx)+1):
            for j in range(min(0,dy),max(0,dx)+1):
                if (i,j) in ((0,0),(dx,dy)):
                    continue
                c = (2*i,2*j)
                lo = []
                hi = []
                okClosed = True
                okOpen = True
                for a in range(2):
                    if D[a] == 0:
                        if abs(c[a]) > 1:
                            okClosed = False
                        if abs(c[a]) >= 1:
                            okOpen = False
                    else:
                        t1 = Fraction(c[a]-1,D[a])
                        t2 = Fraction(c[a]+1,D[a])
                        lo.append(min(t1,t2))
                        hi.append(max(t1,t2))
                tmin = max([Fraction(0)]+lo)
                tmax = min([Fraction(1)]+hi)
                closedHit = ((okClosed) and (tmin <= tmax))
                a = max(lo)
                b = min(hi)
                openHit = ((okOpen) and (a<b) and (a<1) and (b>0))
                if openHit:
                    crossed.append((i,j))
                elif closedHit:
                    touched.append((i,j))
            return crossed,touched

    def shortenPath(self,path): # Removes intermediate nodes
        if len(path) < 3:
            return path[:]
        newPath = [path[0]]
        for i in range(1,len(path)-1):
            d1 =(path[i][0]-path[i-1][0],path[i][1]-path[i-1][1])
            d2 =(path[i+1][0]-path[i][0],path[i+1][1]-path[i][1])
            if d1[0] * d2[1] - d1[1] * d2[0] != 0:
                newPath.append(path[i])
        newPath.append(path[-1]) # Add end point
        return newPath

    def makeGrid(self,val=0):
        xLine = []
        for i in range(self.nx): # Create x line
            xLine.append(val)
        yLine = []
        for i in range(self.ny): # Add an x line to each y line
            yLine.append(xLine.copy())
        return yLine

    def setupGrid(self):
        grid = self.makeGrid(0)
        if self.obstacles != None:
            for i in range(len(self.obstacles)): # Insert obstacles
                grid[self.obstacles[i][1]][self.obstacles[i][0]] = 1

        # Check for start/end collision
        if grid[self.startPoint[1]][self.startPoint[0]] == 1:
            raise ValueError("Start point on obstacle")
        if grid[self.endPoint[1]][self.endPoint[0]] == 1:
            raise ValueError("End point on obstacle")
        
        return grid

    def printMat(self,mat):
        for x,y in enumerate(mat):
            print(f"{x} ; {y}")

    def eucDis(self,a,b): # Diagonal diastance (in units of path cost)
        return (math.sqrt(math.pow(a-self.endPoint[0],2) + math.pow(b-self.endPoint[1],2))) # Estimated cost from position to end point

    def isAny(self,mat,val,inverse = False):
        for i in range(len(mat)): # create x line
            for j in range(len(mat[i])): # add an x line to each y line
                if inverse == False:
                    if mat[i][j] == val:
                        return True
                elif inverse == True:
                    if mat[i][j] != val:
                        return True
        return False

    def getLowIdx(self,mat):
        lowCoord = [0,0]
        lowVal = mat[0][0]
        for i in range(len(mat)):
            for j in range(len(mat[i])):
                if mat[i][j] < lowVal:
                    lowVal = mat[i][j]
                    lowCoord = [i,j]
        return lowCoord

    def aStarSearch(self):
        inf = float('inf')
        g = self.makeGrid(inf) # Cost from start to a given position
        f = self.makeGrid(inf)
        openSpot = self.makeGrid(0)
        closedSpot = self.makeGrid(0)
        parent = self.makeGrid(None)

        g[self.startPoint[1]][self.startPoint[0]] = 0 # Set cost from start to start
        f[self.startPoint[1]][self.startPoint[0]] = self.eucDis(self.startPoint[0],self.startPoint[1]) # Set estimated total path length
        openSpot[self.startPoint[1]][self.startPoint[0]] = 1 # Define start node as open

        while (self.isAny(openSpot,0,True)): #any(any(row) for row in openSpot):
            fMasked = f.copy()
            for i in range(len(fMasked)): # Set all closed values to f=inf
                for j in range(len(fMasked[i])):
                    if openSpot[i][j] == 0:
                        fMasked[i][j] = inf
            
            # Get idx for lowest masked f
            lowestValCoord = self.getLowIdx(fMasked)
            cx = lowestValCoord[1]
            cy = lowestValCoord[0]

            # Check for completion
            if ((cx==self.endPoint[0]) and (cy==self.endPoint[1])):
                self.found = True
                break

            # Close node
            openSpot[cy][cx] = 0
            closedSpot[cy][cx] = 1
            
            # Estimate neighbors
            for i in range(len(self.moves)):
                nxI = cx + self.moves[i][0]
                nyI = cy + self.moves[i][1]
                #nxI = round(abs(nxIu)+self.clearance) * self.sign(nxIu)
                #nyI = round(abs(nyIu)+self.clearance) * self.sign(nyIu)

                if ((nxI < 0) or (nxI >= self.nx) or (nyI < 0) or (nyI >= self.ny)): # Check for out of bounds
                    continue
                elif ((self.grid[nyI][nxI] == 1) or (closedSpot[nyI][nxI]) == 1): # Check for collision
                    continue

                # Avoid squeezing diagonally between obstacles
                if ((self.moves[i][0] != 0) and (self.moves[i][1] != 0) and not (self.cornerCut)):
                    if ((self.grid[cy][nxI] == 1) or (self.grid[nyI][cx] == 1)):
                        continue

                # Calculate cheapest route
                tentative = g[cy][cx] + self.factor
                if tentative < g[nyI][nxI]:
                    g[nyI][nxI] = tentative
                    f[nyI][nxI] = tentative + self.eucDis(nxI,nyI)
                    parent[nyI][nxI] = [cx,cy]
                    openSpot[nyI][nxI] = 1
        
        return parent

    def reconstructPath(self):
        path = [self.endPoint.copy()]
        while self.startPoint != path[-1]:
            path.append(self.parent[path[-1][1]][path[-1][0]])
        path.reverse()
        for i in range(len(path)):
            for j in range(len(path[i])):
                path[i][j] = path[i][j]*self.factor
        return path

# 0 1 s
# 0 0 0
# 0 0 0
# 0 0 0
# g 0 0
#test31 = DegTurnPath(2,4, [2,4], [0,0],[[1,4]],1,1,0,True,6,None)
#test31.printMat(test31.getPath())



class DegTurnPath2:
    def __init__(self,x,y,start,end,obs = None,factr=1,cornerCut=False,inter = 0,clc = 0.5): # x = max x-value, y = max y-value, start = start coordinate, end = end coordinate, obs = list of obstacle coordinates, factr = grid size, cornerCut = enable diagonal movement, inter = steps in collision detection, clc = clearance
        self.factor = factr
        self.nx = x//self.factor +1
        self.ny = y//self.factor +1

        self.cornerCut = cornerCut

        # Normalize input coordinates
        self.startPoint = start
        for i in range(len(self.startPoint)):
            self.startPoint[i] = self.startPoint[i]//self.factor
        self.endPoint = end
        for i in range(len(self.endPoint)):
            self.endPoint[i] = self.endPoint[i]//self.factor
        self.obstacles = obs
        if self.obstacles != None:
            for i in range(len(self.obstacles)):
                for j in range(len(self.obstacles[i])):
                    self.obstacles[i][j] = self.obstacles[i][j]//self.factor

        # Setup grid
        m = round(math.sqrt(2))
        self.moves = [[1,0],[-1,0],[0,1],[0,-1],[m,m],[-m,m],[m,-m],[-m,-m]]
        self.found = False
        self.grid = self.setupGrid()

        # Setup path
        self.parent = self.aStarSearch()
        self.path = [None]
        if self.found != True:
            print("No path found")
        else:
            self.path = self.reconstructPath()
            #self.path = self.shortenPath(self.path)
            self.path = self.eucPath(self.path,inter,clc)
            print("Path found")
        
        #self.printMat(self.path)

    def getPath(self):
        return self.path

    def shortenPath(self,path): # Removes intermediate nodes
        pathPoint = path[0]
        newPath = []
        case = 0
        for i in range(len(path)-1):
            if (((abs(path[i][0] - path[i+1][0]) == 0) and (abs(path[i][1] - path[i+1][1]) != 0))): # Change in y
                if case != 1:
                    #print(case)
                    newPath.append(pathPoint)
                    case = 1
                pathPoint = path[i+1]
            elif (((abs(path[i][1] - path[i+1][1]) == 0) and (abs(path[i][0] - path[i+1][0]) != 0))): # Change in x
                if case != 2:
                    #print(case)
                    newPath.append(pathPoint)
                    case = 2
                pathPoint = path[i+1]
            elif (((path[i][1] - path[i+1][1] < 0) and (path[i][0] - path[i+1][0] < 0)) or ((path[i][1] - path[i+1][1] > 0) and (path[i][0] - path[i+1][0] > 0))): # / shaped change
                if case != 3:
                    #print(case)
                    newPath.append(pathPoint)
                    case = 3
                pathPoint = path[i+1]
            elif (((path[i][1] - path[i+1][1] < 0) and (path[i][0] - path[i+1][0] > 0)) or ((path[i][1] - path[i+1][1] > 0) and (path[i][0] - path[i+1][0] < 0))): # \ shaped change
                if case != 4:
                    #print(case)
                    newPath.append(pathPoint)
                    case = 4
                pathPoint = path[i+1]
        newPath.append(pathPoint) # Add end point
        return newPath

    def eucPath(self,path,inter=0,clc=0.5): # Combines linear and diagonal movement #TODO: make this work properly
        newPath = []
        nextIdx = 0
        for i in range(len(path)):
            if nextIdx <= i:
                newPath.append(path[i])
                nextIdx = i+1
                for j in reversed(range(i+1,len(path))):# Compare to each subsequent point (starting with the last one)
                    if not (self.checkPathCollision(path[i],path[j],inter,clc)): # Check if semi diagonal movement is possible
                        #newPath.append(path[i])
                        nextIdx = j
                        break
        #newPath.append(path[-1]) # Add end point
        return newPath

    def sign(self,val):
        if val < 0:
            return -1
        else:
            return 1

    def checkPathCollision(self,a,b,interval=0,clearance=0.5): # Check for collision in discretized path from a to b
        if a==b: # Avoid calculating same point distance
            #print("a=b detected")
            return False

        if interval <= 0: # Ensure valid interval
            interval = math.hypot(b[0]-a[0],b[1]-a[1])/20
        steps = math.hypot(b[0]-a[0],b[1]-a[1])/interval # Determine steps needed to complete a-b
        dx = (b[0]-a[0])/steps
        dy = (b[1]-a[1])/steps

        stepList = []
        for i in range(round(steps)): # Build discretized path
            stepList.append([a[0]+i*dx,a[1]+i*dy])
        for cx,cy in stepList:
            for gx,gy in self.obstacles: # Compare each point to each obstacle
                curDist = math.hypot(gx-cx,gy-cy)
                #print(curDist<=clearance)
                if curDist <= clearance:
                    #print("collision detected")
                    return True

        #print("no collision detected")
        return False


    def makeGrid(self,val=0):
        xLine = []
        for i in range(self.nx): # Create x line
            xLine.append(val)
        yLine = []
        for i in range(self.ny): # Add an x line to each y line
            yLine.append(xLine.copy())
        return yLine

    def setupGrid(self):
        grid = self.makeGrid(0)
        if self.obstacles != None:
            for i in range(len(self.obstacles)): # Insert obstacles
                grid[self.obstacles[i][1]][self.obstacles[i][0]] = 1

        # Check for start/end collision
        if grid[self.startPoint[1]][self.startPoint[0]] == 1:
            raise ValueError("Start point on obstacle")
        if grid[self.endPoint[1]][self.endPoint[0]] == 1:
            raise ValueError("End point on obstacle")
        
        return grid

    def printMat(self,mat):
        for x,y in enumerate(mat):
            print(f"{x} ; {y}")

    def diagDist(self,a,b): # Diagonal diastance (in units of path cost) #TODO: remove
        m = math
        dx = abs(a-self.endPoint[0])
        dy = abs(b-self.endPoint[1])
        return ((dx + dy)*self.factor + (m.sqrt(self.factor)-2*self.factor) * min(dx,dy)) # Estimated cost from position to end point

    def eucDis(self,a,b): # Euclidean diastance (in units of path cost)
        return (math.sqrt(math.pow(a-self.endPoint[0],2) + math.pow(b-self.endPoint[1],2))) # Estimated cost from position to end point

    def isAny(self,mat,val,inverse = False):
        for i in range(len(mat)): # create x line
            for j in range(len(mat[i])): # add an x line to each y line
                if inverse == False:
                    if mat[i][j] == val:
                        return True
                elif inverse == True:
                    if mat[i][j] != val:
                        return True
        return False

    def getLowIdx(self,mat):
        lowCoord = [0,0]
        lowVal = mat[0][0]
        for i in range(len(mat)):
            for j in range(len(mat[i])):
                if mat[i][j] < lowVal:
                    lowVal = mat[i][j]
                    lowCoord = [i,j]
        return lowCoord

    def aStarSearch(self):
        inf = float('inf')
        g = self.makeGrid(inf) # Cost from start to a given position
        f = self.makeGrid(inf)
        openSpot = self.makeGrid(0)
        closedSpot = self.makeGrid(0)
        parent = self.makeGrid(None)

        g[self.startPoint[1]][self.startPoint[0]] = 0 # Set cost from start to start
        f[self.startPoint[1]][self.startPoint[0]] = self.eucDis(self.startPoint[0],self.startPoint[1]) # Set estimated total path length
        openSpot[self.startPoint[1]][self.startPoint[0]] = 1 # Define start node as open

        while (self.isAny(openSpot,0,True)): #any(any(row) for row in openSpot):
            fMasked = f.copy()
            for i in range(len(fMasked)): # Set all closed values to f=inf
                for j in range(len(fMasked[i])):
                    if openSpot[i][j] == 0:
                        fMasked[i][j] = inf
            
            # Get idx for lowest masked f
            lowestValCoord = self.getLowIdx(fMasked)
            cx = lowestValCoord[1]
            cy = lowestValCoord[0]

            # Check for completion
            if ((cx==self.endPoint[0]) and (cy==self.endPoint[1])):
                self.found = True
                break

            # Close node
            openSpot[cy][cx] = 0
            closedSpot[cy][cx] = 1
            
            # Estimate neighbors
            for i in range(len(self.moves)):
                nxI = cx + self.moves[i][0]
                nyI = cy + self.moves[i][1]

                if ((nxI < 0) or (nxI >= self.nx) or (nyI < 0) or (nyI >= self.ny)): # Check for out of bounds
                    continue
                elif ((self.grid[nyI][nxI] == 1) or (closedSpot[nyI][nxI]) == 1): # Check for collision
                    continue

                # Avoid squeezing diagonally between obstacles
                if ((self.moves[i][0] != 0) and (self.moves[i][1] != 0) and not (self.cornerCut)):
                    if ((self.grid[cy][nxI] == 1) or (self.grid[nyI][cx] == 1)):
                        continue

                # Calculate cheapest route
                tentative = g[cy][cx] + self.factor
                if tentative < g[nyI][nxI]:
                    g[nyI][nxI] = tentative
                    f[nyI][nxI] = tentative + self.eucDis(nxI,nyI)
                    parent[nyI][nxI] = [cx,cy]
                    openSpot[nyI][nxI] = 1
        
        return parent

    def reconstructPath(self):
        path = [self.endPoint.copy()]
        while self.startPoint != path[-1]:
            path.append(self.parent[path[-1][1]][path[-1][0]])
        path.reverse()
        for i in range(len(path)):
            for j in range(len(path[i])):
                path[i][j] = path[i][j]*self.factor
        return path

# 0 1 s
# 0 1 0
# 0 0 0
# 0 0 0
# g 0 0
test41 = DegTurnPath2(2,4, [2,4], [0,0],[[1,4],[1,3]],1,True)
test41.printMat(test41.getPath())

# g 0 1 s
# 0 0 1 0
# 0 0 1 0
# 0 0 1 0
# 0 0 0 0
test42 = DegTurnPath2(3,4, [3,4], [0,4],[[2,4],[2,3],[2,2],[2,1]],1,True)
test42.printMat(test42.getPath())

# 0 1 s
# 0 0 0
# 0 0 0
# 0 0 0
# g 0 0
test43 = DegTurnPath2(2,4, [2,4], [0,0],[[1,4]],1,True)
test43.printMat(test41.getPath())