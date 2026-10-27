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

# Calculate amplitudes
amplitudes = 2 * np.abs(spectrum) / N

displayFunction(frequencies, amplitudes, "DTMF Frequency Spectrum", True)



