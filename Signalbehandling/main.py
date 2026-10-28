from audioRecorder import startRecording
from displayData import displayFunction
from processing import processSignal
from processing import interpretSignal

import numpy as np

from pathlib import Path
import sys

backend_src = Path(__file__).resolve().parents[1] / "pc" / "backend" / "src"
sys.path.insert(0, str(backend_src))

from backend.audio.dtmf_generator import DTMFGenerator  # type: ignore[reportMissingImports]

print("INITIATING VARIABLES")

sampleTime = 2

fs = 48000

print("PROGRAM STARTED")

generator = DTMFGenerator()
generator.transmit(["*123#"])

audioSample = startRecording(sampleTime, fs)

t = np.arange(0, sampleTime, 1/fs)

displayFunction(t, audioSample, "Audio Sample", False)

frequencies, amplitudes = processSignal(t, audioSample, fs)

displayFunction(frequencies, amplitudes, "DTMF Frequency Spectrum", False)

approvedFrequencies = interpretSignal(frequencies, amplitudes)

for approvedFrequency in approvedFrequencies:
    print(approvedFrequency)