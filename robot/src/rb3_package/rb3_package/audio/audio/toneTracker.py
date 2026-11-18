import numpy as np
from queue import Empty, Queue
from threading import Event
from collections import Counter


class toneTracker:
    def __init__(
        self,
        tone_queue: Queue,
        character_queue: Queue,
        stop_event: Event,
        pause_threshold: int = 3,
        
        
    ):
        self.tone_queue = tone_queue
        self.character_queue = character_queue
        self.stop_event = stop_event
        self.pause_threshold = pause_threshold
        self.final_message = ""

        self.pause_count = 0
        self.character_count: dict[str, int] = {}

    def emitCharacter(self, character: str) -> None:
        self.final_message += character
        self.character_queue.put(character)


    def run(self):

        active_character = None
        candidate_character = None
        candidate_count = 0
        confirmation_threshold = 2

        
        self.pause_count = 0

        while not self.stop_event.is_set():
            try:
                current_block = self.tone_queue.get(timeout=0.1)
            except Empty:
                continue

            if not (current_block):
                self.pause_count += 1

                candidate_character = None
                candidate_count = 0

                if self.pause_count > self.pause_threshold:
                    if active_character is not None:
                        

                        self.emitCharacter(active_character)
                        #print(active_character)

                        active_character = None

                continue
        
            self.pause_count = 0

            #Only when change occur do we move on
            if active_character in current_block:
                candidate_count = 0
                candidate_character = None
                continue

            #We will ignore ambiguous blocks
            if len(current_block) != 1:
                candidate_count = 0
                candidate_character = None
                continue

            #length of current_block must now be 1

            current_character = current_block[0]

            #if a clear new character repeats, then increase counter
            if current_character == candidate_character:
                candidate_count += 1
            else:
                candidate_character = current_character
                candidate_count = 1

            if candidate_count>= confirmation_threshold:

                if active_character is not None:

                    self.emitCharacter(active_character)
                    #print(active_character)

                active_character = candidate_character
                candidate_character = None
                candidate_count = 0

        if active_character is not None:

            self.emitCharacter(active_character)
            #print(active_character)


    def getFinalMessage(self):

        return self.final_message

#We need to be able to determine an error rate for the signal so different algorithms can be tested

        

