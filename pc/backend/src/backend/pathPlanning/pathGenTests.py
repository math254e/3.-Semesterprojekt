from pathGeneration import GridPath, DiagonalPath, EuclideanPath

# ---------- GridPath ----------
# Test Cases
#print("---- Functionality testing (GridPath) ----")
#print("-- Basic test: --")
#t1 = GridPath(4,5,[2,5],[2,0],[[3,0],[1,2],[2,2],[4,2],[0,3],[2,4],[3,4]],1) # Basic test
#t1.printMat(t1.getPath())
#print("-- Basic test with factor=25 --")
#t2 = GridPath(100, 125, [50, 125], [50, 0],[[75, 0], [25, 50], [50, 50], [100, 50], [0, 75], [50, 100], [75, 100]], 25) # with factor=25
#t2.printMat(t2.getPath())
#print("-- No path --")
#t3 = GridPath(4,5,[2,5],[2,0],[[3,0],[1,2],[2,2],[4,2],[0,3],[2,4],[3,4],[3,2]],1) # No path
#t3.printMat(t3.getPath())
#print("-- No obstacles --")
#t4 = GridPath(4,5,[2,5],[2,0]) # No obstacles
#t4.printMat(t4.getPath())
#print("-- Expanded grid area --")
#t5 = GridPath(5,6,[2,6],[2,0],[[3,0],[1,2],[2,2],[4,2],[0,3],[2,4],[3,4],[3,2]],1) # Expand grid area
#t5.printMat(t5.getPath())
#print("-- Path requires backwards movement --")
#t6 = GridPath(4,5,[2,5],[2,0],[[1,0],[2,1],[3,1],[3,2],[1,3],[2,4],[3,4],[4,4]],1) # Path requires going backwards
#t6.printMat(t6.getPath())
#print("-- Start and end in the same point --")
#t7 = GridPath(3,3,[2,2],[2,2],[[1,0]],1) # Start = end
#t7.printMat(t7.getPath())


#print("---- Test cases (GridPath) ----")
#print("-- Test case 1 --")
# g 0 0
# 1 1 0
# 0 0 0
# 0 1 1
# 0 0 s
#test1 = GridPath(2,4, [2,0], [0,4],[[1,1],[2,1],[0,3],[1,3]])
#test1.printMat(test1.getPath())

#print("-- Test case 2 --")
# g 1 s
# 0 1 0
# 0 1 0
# 0 1 0
# 0 0 0
#test2 = GridPath(2,4, [2,4], [0,4],[[1,4],[1,3],[1,2],[1,1]])
#test2.printMat(test2.getPath())

#print("-- Test case 3 --")
# 0 0 0
# 0 1 g
# 0 1 0
# 0 1 0
# 0 s 0
#test3 = GridPath(2,4, [1,0], [2,3],[[1,3],[1,2],[1,1]])
#test3.printMat(test3.getPath())

# ---------- DiagonalPath ----------
#print("---- Test cases (DiagonalPath) ----")
#print("-- Test case 1 --")
# g 0 0
# 1 1 0
# 0 0 0
# 0 1 1
# 0 0 s
#test11 = DiagonalPath(2,4, [2,0], [0,4],[[1,1],[2,1],[0,3],[1,3]],1,True)
#test11.printMat(test11.getPath())

#print("-- Test case 2 --")
# g 1 s
# 0 1 0
# 0 1 0
# 0 1 0
# 0 0 0
#test12 = DiagonalPath(2,4, [2,4], [0,4],[[1,4],[1,3],[1,2],[1,1]],1,True)
#test12.printMat(test12.getPath())

#print("-- Test case 3 --")
# 0 0 0
# 0 1 g
# 0 1 0
# 0 1 0
# 0 s 0
#test13 = DiagonalPath(2,4, [1,0], [2,3],[[1,3],[1,2],[1,1]],1,True)
#test13.printMat(test13.getPath())

#print("-- Extra test case --")
# 0 1 s
# 0 1 0
# 0 1 0
# 0 1 0
# g 0 0
#test21 = DiagonalPath(2,4, [2,4], [0,0],[[1,4],[1,3],[1,2],[1,1]],1,True)
#test21.printMat(test21.getPath())

# --------- EuclideanPath ---------
#print("---- Test cases (EuclideanPath) ----")
#print("-- Test case 1 --")
# g 0 0
# 1 1 0
# 0 0 0
# 0 1 1
# 0 0 s
#test31 = EuclideanPath(2,4, [2,0], [0,4],[[1,1],[2,1],[0,3],[1,3]],1,True)
#test31.printMat(test31.getPath())

#print("-- Test case 2 --")
# g 1 s
# 0 1 0
# 0 1 0
# 0 1 0
# 0 0 0
#test32 = EuclideanPath(2,4, [2,4], [0,4],[[1,4],[1,3],[1,2],[1,1]],1,True)
#test32.printMat(test32.getPath())

#print("-- Test case 3 --")
# 0 0 0
# 0 1 g
# 0 1 0
# 0 1 0
# 0 s 0
#test33 = EuclideanPath(2,4, [1,0], [2,3],[[1,3],[1,2],[1,1]],1,True)
#test33.printMat(test33.getPath())

#print("-- Extra test case 1 --")
# 0 1 s
# 0 1 0
# 0 0 0
# 0 0 0
# g 0 0
#test41 = EuclideanPath(2,4, [2,4], [0,0],[[1,4],[1,3]],1,True)
#test41.printMat(test41.getPath())

#print("-- Extra test case 2 --")
# g 0 1 s
# 0 0 1 0
# 0 0 1 0
# 0 0 1 0
# 0 0 0 0
#test42 = EuclideanPath(3,4, [3,4], [0,4],[[2,4],[2,3],[2,2],[2,1]],1,True)
#test42.printMat(test42.getPath())

#print("-- Extra test case 3 --")
# 0 1 s
# 0 0 0
# 0 0 0
# 0 0 0
# g 0 0
#test43 = EuclideanPath(2,4, [2,4], [0,0],[[1,4]],1,True)
#test43.printMat(test43.getPath())