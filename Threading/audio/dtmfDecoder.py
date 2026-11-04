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
        return


    def processSignal(self):
        return