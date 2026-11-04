import numpy as np
from queue import Empty, Queue
from threading import Event

expectedFrequenciesLow = [697, 770, 852, 941]
expectedFrequenciesHigh = [1209, 1336, 1447, 1633]

class dtmfDecoder:
    def __init__(
        self,
        audio_queue: Queue,
        stop_event: Event,  
        sample_rate: int = 48000,
    ):
        self.audio_queue = audio_queue
        self.stop_event = stop_event
        self.sample_rate = sample_rate
        self.preveous_block = None

    def run(self):
        while not self.stop_event.is_set():
            try:
                current_block = self.audio_queue.get(timeout=0.1)
            except Empty:
                continue

            if self.preveous_block is not None:
                blocks = [self.preveous_block, current_block]
                samples = np.concatenate(blocks)

                frequencies, amplitudes = self.processSignal(samples)

                #TEST
                print("Processed window:", len(samples), "samples")
            self.preveous_block = current_block


    def processSignal(self, samples):
        sample_count = len(samples)

        spectrum = np.fft.rfft(samples)
        frequencies = np.fft.rfftfreq(sample_count, d = 1 / self.sample_rate)
        amplitudes = 2 * np.abs(spectrum) / sample_count
        return frequencies, amplitudes

    def getStrongestSignals(self, data, lowerCutoff = 0.01):
        frequencies, amplitudes = data

        #Perhaps it would be best to make it take the top 20% strongest signals instead
        # of removing values under a certain level
        #lowerCutoff = 0.01
        threshold = max(amplitudes) * lowerCutoff

        #Perhaps getting the strongest frequencies should have a method of its own
        strongestFrequencies = []

        for i in range(len(frequencies)):
            frequency = frequencies[i]
            if amplitudes[i] > threshold:
                strongestFrequencies.append(frequency)   

        return strongestFrequencies   
      

    def decodeSignal(self, data, signalMargin = 10):
        frequencies, amplitudes = data

        strongestFrequencies = self.getStrongestSignals(data)

        #signalMargin = 10
        recognizedFrequenciesLow = []
        recognizedFrequenciesHigh = []

        for i in range(len(strongestFrequencies)):
            strongestFrequency = strongestFrequencies[i]

            for j in range(len(expectedFrequenciesLow)):
                expectedFrequencyLow = expectedFrequenciesLow[j]
                expectedFrequencyHigh = expectedFrequenciesHigh[j]

                if expectedFrequencyLow-signalMargin < strongestFrequency < expectedFrequencyLow+signalMargin:
                    recognizedFrequenciesLow.append(expectedFrequencyLow)

                #length of expectedfreq low and high have same length
                if expectedFrequencyHigh-signalMargin < strongestFrequency < expectedFrequencyHigh+signalMargin:
                    recognizedFrequenciesHigh.append(expectedFrequencyHigh)

        return recognizedFrequenciesLow, recognizedFrequenciesHigh