import numpy as np
from queue import Empty, Queue
from threading import Event
from collections import Counter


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
        self.final_message = ""

        self.pause_count = 0
        self.character_count: dict[str, int] = {}


    #check interval
    def run(self):

        #most_probable_character = ""
        #pause = False
        #former_block = None

        collected_characters = []

        while not self.stop_event.is_set():
            try:
                current_block = self.tone_queue.get(timeout=0.1)
            except Empty:
                continue

            if current_block:
                collected_characters.extend(current_block)
                self.pause_count = 0
            else:
                self.pause_count += 1

                if self.pause_count > self.pause_threshold and collected_characters:
                    character, count = Counter(collected_characters).most_common(1)[0]

                    if count > 3:
                        self.final_message += character

                    collected_characters.clear()

        '''
        while pause == False:

            #The detection of a pause seems to be missing, perhaps it should have its own method

            


            element = ""
            i = 0
            for i in range(len(current_block)):
                element = current_block[i]

                collected_characters.append(element)

            most_probable_character, _ = Counter(collected_characters).most_common(1)[0]

            
            if current_block and former_block == None:
                pause = True

            former_block = current_block

        self.final_message += most_probable_character
            
        #if collected_characters.size() > 5:
        #    self.final_message += most_probable_character
        '''
            

    def detectPause(self):
        return self.pause_counter
    
    #Well you could do a pause counter

    def getFinalMessage(self):

        return self.final_message

#We need to be able to determine an error rate for the signal so different algorithms can be tested

#Is there actually a point in creating a whole new class for this functionality...

        

