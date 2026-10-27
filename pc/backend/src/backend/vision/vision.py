import cv2 as cv
import numpy as np
import time



cam = cv.VideoCaptrue(0)

time.sleep(1)

cam.set(cv.CAP_PROP_AUTOFOCUS, 0) # should turn off auto focus if the camera has it


