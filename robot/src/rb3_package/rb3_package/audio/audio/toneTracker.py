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
        mode: str = "legacy",
    ):
        if mode not in ("legacy", "timed"):
            raise ValueError(f"Unknown tone tracking mode: {mode}")
        self.mode = mode
        self.timed_recoveries = 0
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
        # 4 blocks = 2 tones (should be parameter dependant if duration change)
        symbol_interval_blocks = 4
        block = -1
        last_gap_block = -2
        active_start = candidate_start = -1
        last_confirmed_start = None
        packet_open = False
        pending_digit = None

        def emit_confirmed(character, start):
            nonlocal last_confirmed_start, packet_open, pending_digit
            #we only use pending_digit under the conditions
            #  enough time has passed and that it is not a starting symbol
            if (
                pending_digit is not None
                and character != "*"
                and abs(start - last_confirmed_start - 2 * symbol_interval_blocks) <= 1
                #spacing has to be above 7 blocks
            ):
                self.emitCharacter(pending_digit)
                self.timed_recoveries += 1
            pending_digit = None
            self.emitCharacter(character)
            last_confirmed_start = start
            if character in ("*", "#"):
                packet_open = character == "*"
            


        while not self.stop_event.is_set():
            try:
                current_block = self.tone_queue.get(timeout=0.1)
            except Empty:
                continue

            block += 1
            if current_block is None:
                if active_character is not None:
                    emit_confirmed(active_character, active_start)
                    active_character = None
                elif (
                    self.mode == "timed"
                    and packet_open
                    and pending_digit is None
                    and candidate_character is not None
                    and candidate_character in "0123456789"
                    and candidate_count == 1
                    and last_gap_block == candidate_start - 1
                    and block == candidate_start + 1
                    and abs(candidate_start - last_confirmed_start - symbol_interval_blocks) <= 1
                ):
                    pending_digit = candidate_character
                last_gap_block = block
                candidate_character = None
                candidate_count = 0
                continue

            # Ignore ambiguous detections and repeated reports of an active digit.
            if len(current_block) != 1 or current_block[0] == active_character:
                candidate_character = None
                candidate_count = 0
                continue

            current_character = current_block[0]

            if current_character == candidate_character:
                candidate_count += 1
            else:
                candidate_character = current_character
                candidate_start = block
                candidate_count = 1

            if candidate_count >= confirmation_threshold:
                if active_character is not None:
                    emit_confirmed(active_character, active_start)

                
                active_character = candidate_character
                active_start = candidate_start
                candidate_character = None
                candidate_count = 0

        if active_character is not None:
            emit_confirmed(active_character, active_start)

    def getFinalMessage(self):

        return self.final_message

#We need to be able to determine an error rate for the signal so different algorithms can be tested

        

