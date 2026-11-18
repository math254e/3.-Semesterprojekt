import numpy as np
from queue import Empty, Queue
from threading import Event
from collections import Counter
from time import monotonic


class toneTracker:
    def __init__(
        self,
        tone_queue: Queue,
        character_queue: Queue,
        stop_event: Event,
        #pause_threshold: int = 3,
        
        
    ):
        self.tone_queue = tone_queue
        self.character_queue = character_queue
        self.stop_event = stop_event
        #self.pause_threshold = pause_threshold
        self.final_message = ""
        self.last_emitted_at: float | None = None

        #self.pause_count = 0
        #self.character_count: dict[str, int] = {}

    def emitCharacter(self, character: str) -> None:
        self.final_message += character
        self.character_queue.put(character)
        self.last_emitted_at = monotonic()

    
    def timeTracker(self, tone_length = 0.04, pause_length = 0.04):

        if self.last_emitted_at == None:
            return False

        elapsed_time = monotonic() - self.last_emitted_at

        if elapsed_time > (tone_length + pause_length):
            return True

        return False
    
    
        

    def run(self):

        active_character = None
        candidate_character = None
        candidate_count = 0
        confirmation_threshold = 2

        
        #self.pause_count = 0


        while not self.stop_event.is_set():
            try:
                current_block = self.tone_queue.get(timeout=0.1)
            except Empty:
                continue

            #If there is a pause now we should use the last active character and send that
            if current_block is None:
                if active_character is not None:
                    self.emitCharacter(active_character)
                    active_character = None
                candidate_character = None
                candidate_count = 0
                continue

            #if we have an more than one possible character or repeat of same character as before
            if len(current_block) !=1 or current_block[0] == active_character:
                
                #This is here that we would have to implement timer method
                #if self.timeTracker():
                #    if active_character is not None:
                #        self.emitCharacter(active_character)

                candidate_character = None
                candidate_count = 0
                continue

            current_character = current_block[0]

            if current_character == candidate_character:
                candidate_count += 1
            else:
                candidate_character = current_character
                candidate_count = 1
                
            if candidate_count >= confirmation_threshold:
                if active_character is not None:
                    self.emitCharacter(active_character)

                #if there is no active character, then candidate becomes active
                active_character = candidate_character
                candidate_character = None
                candidate_count = 0

        if active_character is not None:
            self.emitCharacter(active_character)



        '''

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
            if active_character == current_block[0]:

                candidate_count = 0
                candidate_character = None

                if self.timeTracker():

                    self.emitCharacter(active_character)
                    
                    #print(active_character)
                    active_character = None
                else:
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

                    #are we not missing a active_character = None here?

                active_character = candidate_character
                candidate_character = None
                candidate_count = 0

        if active_character is not None:

            self.emitCharacter(active_character)
            #print(active_character)

            #are we not missing a active_character = None here?

        '''

    def getFinalMessage(self):

        return self.final_message

#We need to be able to determine an error rate for the signal so different algorithms can be tested

        

