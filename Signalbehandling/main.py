from audioRecorder import startRecording
from displayData import displayFunction
from processing import processSignal, detectRecordedTones

import numpy as np
import sounddevice as sd

sampleTime = 4
fs = 48000

print("PROGRAM STARTED")
#input(f"Press Enter when ready to record for {sampleTime} seconds...")
audioSample = startRecording(sampleTime, fs)
t = np.arange(len(audioSample)) / fs

frequencies, amplitudes = processSignal(t, audioSample, fs)
approvedFrequencies = detectRecordedTones(audioSample, fs)

if not approvedFrequencies:
    print("No DTMF tone pairs detected.")

for approvedFrequency in approvedFrequencies:
    print(approvedFrequency)

#if input("Listen to the recording? [y/N] ").strip().lower() == "y":
#    sd.play(audioSample, samplerate=fs, blocking=True)

displayFunction(frequencies, amplitudes, "DTMF Frequency Spectrum", False)
displayFunction(t, audioSample, "Audio Sample", True)