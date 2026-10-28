from audioRecorder import startRecording
from displayData import displayFunction

import numpy as np

print("INITIATING VARIABLES")

sampleTime = 2

fs = 48000

print("PROGRAM STARTED")

audioSample = startRecording(sampleTime, fs)

t = np.arange(0, sampleTime, 1/fs)

displayFunction(t, audioSample, "Audio Sample", True)

