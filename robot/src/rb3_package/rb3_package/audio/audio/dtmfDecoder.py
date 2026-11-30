import numpy as np
from queue import Empty, Full, Queue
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
        silence_rms: float = 0.01
    ):
        self.audio_queue = audio_queue
        self.tone_queue = tone_queue
        self.stop_event = stop_event
        self.sample_rate = sample_rate
        self.silence_rms = silence_rms
        self.preveous_block = None
        self.system_calibrated = False
        #is it completely idiotic to put this boolean here?
        #  its not used for every method...
        self.background_Noise_freq = []
        self.background_Noise_amp = []

    def run(self):

        if self.system_calibrated == False:
            self.initiateNoiseCalibration()   

        while not self.stop_event.is_set():
            try:
                current_block = self.audio_queue.get(timeout=0.1) #Get only retrieves 1 block from queue
            except Empty:
                continue

            rms = np.sqrt(np.mean(current_block ** 2)) 
            #looks at current_block which is audio samples and takes an
            #  audio mean which take negative values into account

            #This value is then compared to a threshold for silence
            # and also checks if a DTMF pair within sample is even strong enough
            if rms < self.silence_rms or not self.containsDTMFPair(current_block):
                self.tone_queue.put_nowait(None) #change to _put_tone
                self.preveous_block = current_block
                continue

            if self.preveous_block is not None:
                blocks = [self.preveous_block, current_block]
                samples = np.concatenate(blocks)

                

                frequencies, amplitudes = self.removeBackgroundNoise(self.bandPass(self.processSignal(samples)))
                #frequencies, amplitudes = self.processSignal(samples)

                #strongest_indices = np.argsort(amplitudes)[-5:][::-1]

                #print("Top FFT frequencies and amplitudes:")
                #for i in strongest_indices:
                    #print(f"  {frequencies[i]:.0f} Hz: {amplitudes[i]:.8f}")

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

                self.tone_queue.put_nowait(character_data or []) #change to _put_tone
            self.preveous_block = current_block


    def containsDTMFPair(self, samples):
        centered = samples - np.mean(samples) #Moves signal down around x-axis
        energy = np.dot(centered, centered) 
        # dot product gives the total sum of the square of each measurement (scalar)

        if energy == 0:
            return False

        frequencies = np.array(expectedFrequenciesLow + expectedFrequenciesHigh)

        #Just creates array time between each measurement accumulated
        times = np.arange(len(centered)) / self.sample_rate

        

        #Converts the array into a 7x1 matrix
        freqMatrix = frequencies[:, None]

        #Matrix multiplication of 7x1 * 1x960 matrix resulting in 7x960 matrix
        # containing decimal number of how far each sample is relative to frequency
        # SEE VISUAL in frequency table phases for phases .xlx
        phases = freqMatrix @ times[None, :]

        #Multiplies 2Pi to each value to get into radians instead of %
        phases = 2 * np.pi * phases

        #Taking cos gives expected amplitude normalized to 1 being max and -1 being min
        amplitudesCos = np.cos(phases)
        amplitudesSin = np.sin(phases)

        #Makes centered into 7x1 matrix for multiplication
        centeredMatrix = centered[:, None]

        #Doing matrix multiplication of a 7x960 * 960x1 = 7x1 matrix containing
        # the result is a matrix containing signal ratio relative to audio sample
        # for each frequency for both sin and cos version since they both matter
        in_phase = amplitudesCos @ centeredMatrix
        shift_By_90 = amplitudesSin @ centeredMatrix

        #Squares both the matrices (multiplies every value by itself) 
        # and adds them together times 2 and divides it all by a fixed number
        # This fixed number is the square of the samples normalized around x-axis
        # which means we get a ratio between signal and audio for each frequency
        # so result is a 7x1 matrix
        energy_fractions = (
            2 * (in_phase**2 + shift_By_90**2) / (len(centered) * energy)
        )

        #The 7x1 matrix containing signal to audio ratios gets split into the 
        # frequencies belonging to low and high and the largest values for each
        #  is selected
        split = len(expectedFrequenciesLow)
        low = np.max(energy_fractions[:split])
        high = np.max(energy_fractions[split:])

        # We know have a way of evaluating signal to noise

        # Random thresholds that signal has to be over
        if low >= 0.10 and high > 0.10 and low + high > 0.35:
            return True
        else:
            return False
    '''
    def _put_tone(self, item):
        while not self.stop_event.is_set():
            try:
                self.tone_queue.put(item, timeout=0.1)
                return
            except Full:
                continue
    '''
    def initiateNoiseCalibration(self) -> None:
        print("CALIBRATING")
        block_list = []
        collected_amp = []
        selected_frequencies = []
        selected_amplitudes = []
        while len(block_list) < 100 and not self.stop_event.is_set():
            try:
                block_list.append(self.audio_queue.get(timeout=0.1))
            except Empty:
                continue

        if self.stop_event.is_set() or len(block_list) < 2:
            return

        for i in range(len(block_list)-1):
            current_block = block_list[i+1]
            preveous_block = block_list[i]

            blocks = [preveous_block, current_block]

            samples = np.concatenate(blocks)
            
            frequencies, amplitudes = self.bandPass(self.processSignal(samples))

            collected_amp.append(amplitudes)

        collected_amp = np.mean(collected_amp, axis=0) 
        #Axis determines the interpretation of taking mean of an array
        #axis 0 = takes average of n'th element in each array, axis 1 = average of arrays
        #axis 0 of [[3, 2], [5, 4]] = 4,3 
        # axis 1 of same would be 2.5,4.5 
        # no axis would be a total average of 3.5

        for i in range(min(10, len(collected_amp))):
            max_index = np.argmax(collected_amp)
            max_value = collected_amp[max_index]
            selected_amplitudes.append(max_value)
            selected_frequencies.append(frequencies[max_index])

            collected_amp = np.delete(collected_amp, max_index)
            frequencies = np.delete(frequencies, max_index)
        
        self.background_Noise_freq = selected_frequencies
        self.background_Noise_amp = selected_amplitudes
        print("DONE CALIBRATING")
        print("READY TO RECIEVE!")
        self.system_calibrated = True


    def removeBackgroundNoise(self, processedSamples):

        if not self.system_calibrated:
            raise ValueError("Background noise has not been calibrated.")

        frequencies, amplitudes = processedSamples

        for i in range(len(frequencies)):
            for j in range(len(self.background_Noise_freq)):
                if self.background_Noise_freq[j] == frequencies[i]:
                    amplitudes[i] -= self.background_Noise_amp[j]

        return frequencies, amplitudes

    def bandPass(self, processedSamples):
        bandpass_low = 300
        bandpass_high = 1800

        frequencies, amplitudes = processedSamples
        
        for i in range(len(frequencies)):
            if frequencies[i] < bandpass_low or frequencies[i] > bandpass_high:
                amplitudes[i] = 0
        
        return frequencies, amplitudes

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

 
