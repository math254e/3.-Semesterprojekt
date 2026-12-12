import numpy as np
from numbers import Real
from queue import Empty, Full, Queue
from threading import Event

from time import time

expectedFrequenciesLow = [697, 770, 852, 941]
expectedFrequenciesHigh = [1209, 1336, 1477]

class dtmfDecoder:
    def __init__(
        self,
        audio_queue: Queue,
        tone_queue: Queue,
        stop_event: Event, 

        sample_rate: int = 48000,
        silence_rms: float = 0.002,
        #tone_duration: float = 0.04,
        #pause_duration: float = 0.04,

        calibrated_filter: str = None,
        filter_type: tuple = ("bandpass",(300, 1800)),
        processing_method: str = "fourier",
        signal_strength_analysis: tuple = (0.1, 0.35)

    ):
        self.audio_queue = audio_queue
        self.tone_queue = tone_queue
        self.stop_event = stop_event
        self.sample_rate = sample_rate
        self.silence_rms = silence_rms
        #self.tone_duration = tone_duration
        #self.pause_duration = pause_duration
        self.calibrated_filter = calibrated_filter
        self.filter_type = filter_type
        self.processing_method = processing_method
        self.signal_strength_analysis = signal_strength_analysis

        self.preveous_block = None
        self.system_calibrated = False
        #is it completely idiotic to put this boolean here?
        #  its not used for every method...
        self.background_Noise_freq = []
        self.background_Noise_amp = []
        self.rms_samples = []

        

    def run(self):

        start_time = time() * 1000

        if self.calibrated_filter == None:
            pass
        elif self.valid_calibration_file(self.calibrated_filter):
            self.load_calibration_file(self.calibrated_filter)
        else:
            self.initiateNoiseCalibration()

        

        if self.signal_strength_analysis == None:
            pass
        else:
            print()

          

        while not self.stop_event.is_set():
            try:
                current_block = self.audio_queue.get(timeout=0.1) #Get only retrieves 1 block from queue
            except Empty:
                continue

            block_rms = self.rms(current_block)
            elapsed_time_ms = (time() * 1000) - start_time
            self.rms_samples.append((block_rms, elapsed_time_ms))
            print(f"RMS: {block_rms}, TIME: {elapsed_time_ms}\n")

            detection_samples = current_block
            if self.processing_method == "goertzel":
                if self.preveous_block is None:
                    self.preveous_block = current_block
                    self._put_tone(None)
                    continue
                detection_samples = np.concatenate((self.preveous_block, current_block))
            if self.processing_method == "goertzel":
                rms = self.rms(detection_samples)
            else:
                rms = block_rms

            #This value is then compared to a threshold for silence
            # and also checks if a DTMF pair within sample is even strong enough
            if rms < self.silence_rms or not self.containsDTMFPair(detection_samples):
                self._put_tone(None)
                self.preveous_block = current_block
                continue

            if self.preveous_block is not None:
                blocks = [self.preveous_block, current_block]
                samples = detection_samples if self.processing_method == "goertzel" else np.concatenate(blocks)

                if self.processing_method == "fourier":
                    if self.calibrated_filter and self.system_calibrated:
                        frequencies, amplitudes = self.removeBackgroundNoise(self.activeFilter(self.processSignal(samples)))
                    else:
                        frequencies, amplitudes = self.activeFilter(self.processSignal(samples))

                    recognized_low, recognized_high = self.decodeSignal((frequencies, amplitudes))
                    character_data = self.getPossibleCharacters(recognized_high, recognized_low)
                    
                elif self.processing_method == "goertzel":
                    if self.calibrated_filter and self.system_calibrated:
                        frequencies, amplitudes = self.removeBackgroundNoise(self.activeFilter(self.goertzel(samples)))
                    else:
                        frequencies, amplitudes = self.activeFilter(self.goertzel(samples))

                    split = len(expectedFrequenciesLow)
                    low_index = np.argmax(amplitudes[:split])
                    high_index = split + np.argmax(amplitudes[split:])
                    character_data = self.getPossibleCharacters(
                        [(frequencies[high_index], amplitudes[high_index])],
                        [(frequencies[low_index], amplitudes[low_index])],
                    )
                    
                elif self.processing_method == "both":
                    print()
                else:
                    raise ValueError("PROCCESSING METHOD REQUIRED NOT SPECIFIED!")


                self._put_tone(character_data or [])
            self.preveous_block = current_block

    def goertzel(self, samples):

        analysis = self.signal_strength_analysis
        analasys_requirements = isinstance(analysis, (tuple, list)) and len(analysis) == 2 and all(isinstance(value, Real) and not isinstance(value, bool) for value in analysis)
                
        if not analasys_requirements:
            raise ValueError("signal_strength_analysis must contain exactly two numeric values")
        threshold_low, threshold_high = analysis

        centered = samples - np.mean(samples) #Moves signal down around x-axis
        energy = np.dot(centered, centered) 
        # dot product gives the total sum of the square of each measurement (scalar)

        frequencies = np.array(expectedFrequenciesLow + expectedFrequenciesHigh)

        if energy == 0:
            return frequencies, np.zeros(len(frequencies))

        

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

        # We now have a way of evaluating signal to noise

        amplitudes = np.sqrt(energy_fractions.ravel())

        #if low >= threshold_low and high > threshold_low and low + high > threshold_high:
        #    return frequencies, amplitudes
        #else:
        #    return frequencies, np.zeros(len(frequencies))

        return frequencies, amplitudes

    def rms(self, block):
        #root mean square
        #looks at current_block which is audio samples and takes an
        #  audio mean which take negative values into account
        centered = block - np.mean(block)

        rms = np.sqrt(np.mean(centered ** 2)) 

        return rms 

    def activeFilter(self, processed_samples):
        if self.filter_type == None:
            frequencies, amplitudes = processed_samples
            return frequencies, amplitudes
        elif self.filter_type[0] == "band_pass":
            self.bandPass(self.processSignal(processed_samples))
        elif self.filter_type[0] == "low_pass":
            self.lowPass(self.processSignal(processed_samples))
        elif self.filter_type[0] == "high_pass":
            self.high(self.processSignal(processed_samples))

    def lowPass(self, processed_samples):
        high_threshold = self.filter_type[1]
        frequencies, amplitudes = processed_samples

        for i in range(len(frequencies)):
            if frequencies[i] > high_threshold:
                amplitudes[i] = 0

        return frequencies, amplitudes

    def highPass(self, processed_samples):
        low_threshold = self.filter_type[1]
        frequencies, amplitudes = processed_samples

        for i in range(len(frequencies)):
            if frequencies < low_threshold:
                amplitudes[i] = 0

        return frequencies, amplitudes

    def bandPass(self, processed_samples):
            bandpass_low, bandpass_high = self.filter_type[1]
    
            frequencies, amplitudes = processed_samples
            
            for i in range(len(frequencies)):
                if frequencies[i] < bandpass_low or frequencies[i] > bandpass_high:
                    amplitudes[i] = 0
            
            return frequencies, amplitudes

    def containsDTMFPair(self, samples):

        analysis = self.signal_strength_analysis
        analasys_requirements = isinstance(analysis, (tuple, list)) and len(analysis) == 2 and all(isinstance(value, Real) and not isinstance(value, bool) for value in analysis)
                
        if not analasys_requirements:
            raise ValueError("signal_strength_analysis must contain exactly two numeric values")
        threshold_low, threshold_high = analysis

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

        # We now have a way of evaluating signal to noise

        # Random thresholds that signal has to be over
        if low >= threshold_low and high > threshold_low and low + high > threshold_high:
            return True
        else:
            return False
    
    def _put_tone(self, item):
        while not self.stop_event.is_set():
            try:
                self.tone_queue.put(item, timeout=0.1)
                return
            except Full:
                continue
    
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

    def processSignal(self, samples):
        sample_count = len(samples)

        fft_size = 2 * sample_count
        spectrum = np.fft.rfft(samples, n=fft_size)
        frequencies = np.fft.rfftfreq(fft_size, d = 1 / self.sample_rate)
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

 
