import numpy as np
from queue import Empty, Queue
from threading import Event


class toneTracker:
    def __init__(
        self,
        tone_queue: Queue,
        stop_event: Event,
        pause_threshold: int = 3,
        
    ):
        self.tone_queue = tone_queue
        self.stop_event = stop_event
        self.pause_threshold = pause_threshold

        self.pause_count = 0
        self.character_count: dict[str, int] = {}


    #check interval
    def run(self):
        while not self.stop_event.is_set():
            try:
                current_block = self.audio_queue.get(timeout=0.1)
            except Empty:
                continue
        return


#We need to be able to determine an error rate for the signal so different algorithms can be tested

#Is there actually a point in creating a whole new class for this functionality...

        

