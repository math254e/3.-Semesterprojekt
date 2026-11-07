import numpy as np
from queue import Empty, Queue
from threading import Event


class toneTracker:
    def __init__(
        self,
        audio_queue: Queue,
        stop_event: Event,
        sample_rate: int = 48000
    ):
        self.audio_queue = audio_queue
        self.stop_event = stop_event
        self.sample_rate = sample_rate


    #check interval
    def checkInteval(self):
        
        return




#Is there actually a point in creating a whole new class for this functionality...

        

