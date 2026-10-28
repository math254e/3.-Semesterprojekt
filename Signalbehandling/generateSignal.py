from displayData import displayFunction
from displayData import displayDataFile
from displayData import readDataFile 


import numpy as np

# Sampling
fs = 16000
duration = 1.0
t = np.arange(0, duration, 1/fs)

# DTMF signal representing digit 5
f1 = 770
f2 = 1336

dtmf = np.sin(2*np.pi*f1*t) + np.sin(2*np.pi*f2*t)

# Unwanted high-frequency interference
noise_frequency = 6664
noise_amplitude = 0.4

noise = noise_amplitude * np.sin(2*np.pi*noise_frequency*t)

# Received signal
received_signal = dtmf + noise

displayFunction(t[:500], received_signal[:500])

import matplotlib.pyplot as plt

# Calculate Fourier transform
N = len(received_signal)

spectrum = np.fft.rfft(received_signal)

# Determine frequency of each FFT bin
frequencies = np.fft.rfftfreq(N, d=1/fs)

#Frequencies should only consist
# of two signals from the catalog, any other is noise...

#if frequency j-20< frequencies[i] < j+20
#for loop inside for loop one for frequencies we are looking for
# others for the biggest 2 or more sources for frequencies

# Calculate amplitudes
amplitudes = 2 * np.abs(spectrum) / N

displayFunction(frequencies, amplitudes, "DTMF Frequency Spectrum", True)
'''
for i in range(len(frequencies)):
    print(frequencies[:i])

for i in amplitudes:
    for j, amplitude in enumerate(amplitudes):
        if amplitude > 200.1:
            print(f"{frequencies[j]} Hz: amplitude {amplitude}")
'''

expectedFrequencies = [697, 770, 852, 941, 1209, 1336, 1447]

strongestSignals = []
for i in range(len(frequencies)):
    if(amplitudes[i] > 0.1):
        strongestSignals.append(frequencies[i])

for strongestSignal in strongestSignals:
    print(strongestSignal)


print("Section 2:")

amplitudeThreshold = 0.1
approvedFrequencies = []

for j in range(len(strongestSignals)):
    for i in range(len(expectedFrequencies)):
        if(expectedFrequencies[i]+amplitudeThreshold > strongestSignals[j] > expectedFrequencies[i]-amplitudeThreshold):
            approvedFrequencies.append(strongestSignals[j])

for approvedFrequency in approvedFrequencies:
    print(approvedFrequency)