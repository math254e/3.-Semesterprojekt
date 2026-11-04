import numpy as np
from queue import Empty, Queue
from threading import Event

expectedSignalsLow = [697, 770, 852, 941]
expectedSignalsHigh = [1209, 1336, 1447, 1633]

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