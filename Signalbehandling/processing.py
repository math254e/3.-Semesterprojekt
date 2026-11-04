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
    frequencyToleranceHz = 10
    minimumAmplitude = np.max(amp) * 0.2
    approvedFrequencies = []

    strongestSignals = []
    for i in range(len(freq)):
        if(amp[i] > minimumAmplitude):
            strongestSignals.append(freq[i])

    for j in range(len(strongestSignals)):
        for i in range(len(expectedFrequencies)):
            if(expectedFrequencies[i]+frequencyToleranceHz > strongestSignals[j] > expectedFrequencies[i]-frequencyToleranceHz):
                approvedFrequencies.append(expectedFrequencies[i])

    approvedFrequencies_unique = list(dict.fromkeys(approvedFrequencies))
    return approvedFrequencies_unique

def detectRecordedTones(audio, fs):
    """Return unique DTMF frequencies confirmed in consecutive 100 ms windows."""
    expected = np.array([697, 770, 852, 941, 1209, 1336, 1477, 1633])
    size = int(0.1 * fs)
    hop = size // 4
    freq = np.fft.rfftfreq(fs, 1 / fs)
    dtmf_band = (freq >= 600) & (freq <= 1750)
    candidate_pair = None
    found = set()
    for start in range(0, len(audio) - size + 1, hop):
        previous_pair = candidate_pair
        candidate_pair = None
        frame = audio[start:start + size]
        frame = (frame - np.mean(frame)) * np.hanning(size)
        amp = np.abs(np.fft.rfft(frame, n=fs))
        levels = np.array([amp[np.abs(freq - f) <= 10].max() for f in expected])
        low = int(np.argmax(levels[:4]))
        high = 4 + int(np.argmax(levels[4:]))
        noise = np.median(amp[dtmf_band])
        # Require both groups, distinct peaks, and energy above background.
        if min(levels[low], levels[high]) <= max(6 * noise, 1e-12):
            continue
        if min(levels[low], levels[high]) < 0.2 * amp[dtmf_band].max():
            continue
        if levels[low] < 2 * np.max(np.delete(levels[:4], low)):
            continue
        if levels[high] < 2 * np.max(np.delete(levels[4:], high - 4)):
            continue
        candidate_pair = (int(expected[low]), int(expected[high]))
        # A single accepted window is insufficient to confirm a pair.
        if candidate_pair == previous_pair:
            found.update(candidate_pair)
    return sorted(found)