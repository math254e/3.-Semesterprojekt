import numpy as np
from queue import Empty, Queue
from threading import Event

expectedFrequenciesLow = [697, 770, 852, 941]
expectedFrequenciesHigh = [1209, 1336, 1477]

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
                recognized_low, recognized_high = self.decodeSignal((frequencies, amplitudes))

                #print("Detected low frequencies:", self.removeDuplicateFrequencies(recognized_low))
                #print("Detected high frequencies:", self.removeDuplicateFrequencies(recognized_high))

                print("Detected low frequencies:", self.getPossibleCharacters(recognized_high, recognized_low))
            self.preveous_block = current_block


    def processSignal(self, samples):
        sample_count = len(samples)

        spectrum = np.fft.rfft(samples)
        frequencies = np.fft.rfftfreq(sample_count, d = 1 / self.sample_rate)
        amplitudes = 2 * np.abs(spectrum) / sample_count
        return frequencies, amplitudes

    def getStrongestSignals(self, data, lowerCutoff = 0.2):
        frequencies, amplitudes = data

        #Perhaps it would be best to make it take the top 20% strongest signals instead
        # of removing values under a certain level
        #lowerCutoff = 0.01
        threshold = np.max(amplitudes) * lowerCutoff

        #Perhaps getting the strongest frequencies should have a method of its own
        strongestFrequencies = []

        for i in range(len(frequencies)):
            frequency = frequencies[i]
            if amplitudes[i] > threshold:
                strongestFrequencies.append(frequency)   

        return strongestFrequencies   

    def removeDuplicateFrequencies(self, frequencies):
        singleFrequencies = list(dict.fromkeys(frequencies))

        return singleFrequencies

    def getPossibleCharacters(self, frequenciesHigh, frequenciesLow):

        freqHigh = self.removeDuplicateFrequencies(frequenciesHigh)
        freqLow = self.removeDuplicateFrequencies(frequenciesLow)

        numberOfSolutions = (len(freqHigh) * len(freqLow))

        if numberOfSolutions == 0:
            return
        #Should raise error saying no solutions possible

        DTMFDecipherTable = [
            ["1", "2", "3"],
            ["4", "5", "6"],
            ["7", "8", "9"],
            ["*", "0", "#"],
        ]

        possibleCharacters = []

        for i in range(len(freqHigh)):
            freqHigh_i = freqHigh[i]
            n_dtmf = None

            for n in range(len(expectedFrequenciesHigh)):
                expectedFrequencyHigh = expectedFrequenciesHigh[n]
                if freqHigh_i == expectedFrequencyHigh:
                    n_dtmf = n #value of n must be saved  
                    break
                     
            if n_dtmf is None: # [0000] and [770] should not give a result!
                continue
            
            for k in range(len(freqLow)):
                freqLow_i = freqLow[k]

                for m in range(len(expectedFrequenciesLow)):
                    expectedFrequencyLow = expectedFrequenciesLow[m]
                    if freqLow_i == expectedFrequencyLow:
                        m_dtmf = m #value of m must be saved

                        possibleCharacters.append(DTMFDecipherTable[m_dtmf][n_dtmf])

                        break
                                    
        return possibleCharacters
                

        
        
        return

    def decodeSignal(self, data, signalMargin = 15):
        frequencies, amplitudes = data

        strongestFrequencies = self.getStrongestSignals(data)

        #signalMargin = 10
        recognizedFrequenciesLow = []
        recognizedFrequenciesHigh = []

        for i in range(len(strongestFrequencies)):
            strongestFrequency = strongestFrequencies[i]

            for j in range(len(expectedFrequenciesLow)):
                expectedFrequencyLow = expectedFrequenciesLow[j]

                if expectedFrequencyLow-signalMargin < strongestFrequency < expectedFrequencyLow+signalMargin:
                    recognizedFrequenciesLow.append(expectedFrequencyLow)

            for j in range(len(expectedFrequenciesHigh)):
                expectedFrequencyHigh = expectedFrequenciesHigh[j]
            
                if expectedFrequencyHigh-signalMargin < strongestFrequency < expectedFrequencyHigh+signalMargin:
                    recognizedFrequenciesHigh.append(expectedFrequencyHigh)

        

        return recognizedFrequenciesLow, recognizedFrequenciesHigh

    #SOME OF THESE IMPLEMENTATIONS FITS IN THIS CLASS; OTHERS MAY BE IN TONETRACKER
    #The next thing would be to add a method to combine 2 or
    #  more signals and interpret that as a character - since a 
    # lot of times several frequencies are present, but only one note
    # is being played, this kind of logic only works when there is one solution
    # if multiple solutions exist, well then we need to return false 

    #We also need to only count a signal once, so 1336, 1336 is not a possible result (DONE!)

    #Then we need to combine detections that occur in sequence without a significant break
    # in the middle as the same tone, and different tones if a break exists and by break
    # is meant a tone that has several possible solutions for x repatetions in a row

 