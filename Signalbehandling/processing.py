import numpy as np
import matplotlib.pyplot as plt




#Well the program need to be able to print the result as they come!
def processSignal(t, y, fs = 48000):
    N = len(y)
    spectrum = np.fft.rfft(y)
    frequencies = np.fft.rfftfreq(N, d=1/fs)
    amplitudes = 2 * np.abs(spectrum) / N

    return frequencies, amplitudes

def interpretSignal(freq, amp):

    expectedFrequencies = [697, 770, 852, 941, 1209, 1336, 1477]
    amplitudeThreshold = 10
    minimumAmplitude = 0.01
    approvedFrequencies = []

    strongestSignals = []
    for i in range(len(freq)):
        if(amp[i] > minimumAmplitude):
            strongestSignals.append(freq[i])

    for strongestSignal in strongestSignals:
        print(strongestSignal)

    for j in range(len(strongestSignals)):
        for i in range(len(expectedFrequencies)):
            if(expectedFrequencies[i]+amplitudeThreshold > strongestSignals[j] > expectedFrequencies[i]-amplitudeThreshold):
                approvedFrequencies.append(strongestSignals[j])

    return approvedFrequencies