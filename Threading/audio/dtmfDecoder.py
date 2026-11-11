import numpy as np
from queue import Empty, Queue
from threading import Event

expectedFrequenciesLow = [697, 770, 852, 941]
expectedFrequenciesHigh = [1209, 1336, 1477]

class dtmfDecoder:
    def __init__(
        self,
        audio_queue: Queue,
        tone_queue: Queue,
        stop_event: Event,  
        sample_rate: int = 48000,
    ):
        self.audio_queue = audio_queue
        self.tone_queue = tone_queue
        self.stop_event = stop_event
        self.sample_rate = sample_rate
        self.preveous_block = None

    def run(self):
        while not self.stop_event.is_set():
            try:
                current_block = self.audio_queue.get(timeout=0.1) #Get only retrieves 1 block from queue
            except Empty:
                continue

            if self.preveous_block is not None:
                blocks = [self.preveous_block, current_block]
                samples = np.concatenate(blocks)

                frequencies, amplitudes = self.processSignal(samples)

                #strongest_indices = np.argsort(amplitudes)[-5:][::-1]

                #print("Top FFT frequencies and amplitudes:")
                #for i in strongest_indices:
                #    print(f"  {frequencies[i]:.0f} Hz: {amplitudes[i]:.8f}")

                #print("Strongest amplitude:", np.max(amplitudes))
                #print("Current cutoff:", np.max(amplitudes) * 0.2)

                recognized_low, recognized_high = self.decodeSignal((frequencies, amplitudes))

                #print("Detected low frequencies:", self.removeDuplicateFrequencies(recognized_low))
                #print("Detected high frequencies:", self.removeDuplicateFrequencies(recognized_high))

                #for target in (697, 1209):
                #    i = np.argmin(np.abs(frequencies - target))
                #    print(f"Near {target} Hz: {amplitudes[i]:.8f}")

                #print("Current cutoff:", np.max(amplitudes) * 0.2)
                
                #THIS here will be where tone_queue gets appended, look at audioRecorder and take code
                character_data = self.getPossibleCharacters(recognized_high, recognized_low)

                #print("Detected Characters:", character_data)

                self.tone_queue.put_nowait(character_data or [])
            self.preveous_block = current_block


    def processSignal(self, samples):
        sample_count = len(samples)

        spectrum = np.fft.rfft(samples)
        frequencies = np.fft.rfftfreq(sample_count, d = 1 / self.sample_rate)
        amplitudes = 2 * np.abs(spectrum) / sample_count
        return frequencies, amplitudes

    def getStrongestSignals(self, data, lowerCutoff = 0.2):
        frequencies, amplitudes = data

        #if np.max(amplitudes) < 0.00004: #Should be made into threshold variable
        #    return []

        #Perhaps it would be best to make it take the top 20% strongest signals instead
        # of removing values under a certain level
        #lowerCutoff = 0.01
        dtmf_region = (frequencies >= 650) & (frequencies <= 1550)
        threshold = np.max(amplitudes[dtmf_region]) * lowerCutoff
        #threshold = np.max(amplitudes) * lowerCutoff

        #Perhaps getting the strongest frequencies should have a method of its own
        strongestFrequencies = []

        for i in range(len(frequencies)):
            frequency = frequencies[i]
            if amplitudes[i] > threshold:
                strongestFrequencies.append((frequency, amplitudes[i]))   

        return strongestFrequencies   

    def removeDuplicateFrequencies(self, frequencies):
        singleFrequencies = list(dict.fromkeys(frequencies))

        return singleFrequencies

    def filterByAmplitude(self, frequencies):
        #Why tf did you not do this is getStrongestFrequencies...
        selectedFrequencies = []
        strongest_amplitude = 0.0
        amplitude_ratio = 0.6

        #Getting strongest frequency
        for i in range(len(frequencies)):
            freq, amplitude = frequencies[i]

            if amplitude > strongest_amplitude:
                strongest_amplitude = amplitude

        #Appending all frequencies that are near strongest
        for i in range(len(frequencies)):
            freq, amplitude = frequencies[i]

            if amplitude > 0 and amplitude >= strongest_amplitude * amplitude_ratio:
                selectedFrequencies.append(freq)


        return selectedFrequencies

    def getPossibleCharacters(self, frequenciesHigh, frequenciesLow):

        freqHigh = self.filterByAmplitude(frequenciesHigh)
        freqLow = self.filterByAmplitude(frequenciesLow)

        freqHigh = self.removeDuplicateFrequencies(freqHigh)
        freqLow = self.removeDuplicateFrequencies(freqLow)


        '''
        amplitudesHigh = []
        freqHigh = []
        for i in range(len(frequenciesHigh)):
            frequency, amplitude = frequenciesHigh[i]
            freqHigh.append(frequency)
            amplitudesHigh.append(amplitude)

        #Here we sort out the frequencies that are much lower than the others
        location, value = max(enumerate(amplitudesHigh), key=lambda item: item[1])


        

        freqLow = []
        for i in range(len(frequenciesLow)):
            frequency, amplitude = frequenciesLow[i]
            freqLow.append(frequency)

        
        '''
        #Removes duplicate frequencies and extracts frequencies and leaves amplitudes

        numberOfSolutions = (len(freqHigh) * len(freqLow))

        if numberOfSolutions == 0:
            return None

        if numberOfSolutions > 3: #If more than 3 characters can be decoded, well then it must be noise
            return None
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
                

    def decodeSignal(self, data, signalMargin = 15):
        frequencies, amplitudes = data

        strongestFrequencies = self.getStrongestSignals(data)

        #signalMargin = 10
        recognizedFrequenciesLow = []
        recognizedFrequenciesHigh = []

        for i in range(len(strongestFrequencies)):
            strongestFrequency, amplitude = strongestFrequencies[i]

            for j in range(len(expectedFrequenciesLow)):
                expectedFrequencyLow = expectedFrequenciesLow[j]

                if expectedFrequencyLow-signalMargin < strongestFrequency < expectedFrequencyLow+signalMargin:
                    recognizedFrequenciesLow.append((expectedFrequencyLow, amplitude))

            for j in range(len(expectedFrequenciesHigh)):
                expectedFrequencyHigh = expectedFrequenciesHigh[j]
            
                if expectedFrequencyHigh-signalMargin < strongestFrequency < expectedFrequencyHigh+signalMargin:
                    recognizedFrequenciesHigh.append((expectedFrequencyHigh, amplitude))

        

        return recognizedFrequenciesLow, recognizedFrequenciesHigh

    #We need to mark outputs with possible characters over a certain level,
    #  so if 1,2,3 are possabilities, well perhaps it is just noise...

    #Then we need to combine detections that occur in sequence without a significant break
    # in the middle as the same tone, and different tones if a break exists and by break
    # is meant a tone that has several possible solutions for x repatetions in a row

 
