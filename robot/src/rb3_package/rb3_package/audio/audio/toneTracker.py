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
        mode: str = "character_correction", 
        #Character_correction enables character_correction
        # candidate_character just disables it and anything 
        # else returns error

        # Perhaps still add legacy mode?
        *,
        block_ms: int = 20,
    ):
        if mode not in ("character_correction", "candidate_character"):
            raise ValueError(f"Unknown tone tracking mode: {mode}")
        self.mode = mode
        self.block_ms = block_ms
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
        symbol_interval_blocks = round(80 / self.block_ms)
        timing_tolerance_blocks = max(1, round(20 / self.block_ms))
        block = -1
        last_gap_block = -2
        consecutive_silence = 0
        active_start = candidate_start = -1
        last_confirmed_start = None
        packet_open = False
        pending_digit: list[str] = []
        uncertain_characters_appended = 1
        symbols_emitted_count = 0
        max_uncertain_in_checksum = False

        def emit_confirmed(character, start):
            nonlocal max_uncertain_in_checksum, symbols_emitted_count, uncertain_characters_appended, last_confirmed_start, packet_open
            #we only use pending_digit under the conditions
            #  enough time has passed and that it is not a starting symbol
            if (
                pending_digit
                and character != "*"
                and abs(
                    start - last_confirmed_start - ((len(pending_digit) + 1) * symbol_interval_blocks)
                    ) <= timing_tolerance_blocks
                #spacing has to be above 7 blocks
            ):  #or statement if no. of ? exceed...

                for digit in pending_digit:
                    output = digit
                    if self.mode == "character_correction" and uncertain_characters_appended < 2:
                        if not self.inChecksum(symbols_emitted_count) or not max_uncertain_in_checksum:
                            output = "?"
                            uncertain_characters_appended += 1
                            max_uncertain_in_checksum = self.inChecksum(symbols_emitted_count)

                    self.emitCharacter(output)
                    symbols_emitted_count += 1
                    self.timed_recoveries += 1

                #        elif uncertain_characters_appended < 2 and not max_uncertain_in_checksum:
                #            self.emitCharacter("?")
                #            uncertain_characters_appended += 1
                #            symbols_emitted_count += 1
                #            max_uncertain_in_checksum = True
                #        else:
                #            self.emitCharacter(pending_digit)
                #            symbols_emitted_count += 1
                #        
                # keep these in case we need to go "back".

                #    else:
                #        self.emitCharacter(pending_digit)
                #        symbols_emitted_count += 1

                #    self.timed_recoveries += 1

            elif (
                not pending_digit
                and uncertain_characters_appended < 2
                and self.mode == "character_correction"
                and packet_open
                and character != "*"
                and abs(start - last_confirmed_start - 2 * symbol_interval_blocks) <= timing_tolerance_blocks
                #make that last requirement into method later...
            ):
                if not self.inChecksum(symbols_emitted_count):
                    self.emitCharacter("?")
                    uncertain_characters_appended += 1
                    symbols_emitted_count += 1
                    max_uncertain_in_checksum = False
                    self.timed_recoveries += 1
                elif uncertain_characters_appended < 2 and not max_uncertain_in_checksum:
                    self.emitCharacter("?")
                    uncertain_characters_appended += 1
                    symbols_emitted_count += 1
                    max_uncertain_in_checksum = True
                    self.timed_recoveries += 1

            elif (
                not pending_digit
                and self.mode == "character_correction"
                and packet_open
                and character != "*"
                and uncertain_characters_appended == 0
                and abs(start - last_confirmed_start - 3 * symbol_interval_blocks) <= timing_tolerance_blocks
            ):
                first_in_checksum = bool(self.inChecksum(symbols_emitted_count))
                second_in_checksum = bool(self.inChecksum(symbols_emitted_count + 1))
                if not (first_in_checksum and second_in_checksum):
                    self.emitCharacter("?")
                    self.emitCharacter("?")
                    symbols_emitted_count += 2
                    uncertain_characters_appended += 2
                    self.timed_recoveries += 2
                    max_uncertain_in_checksum = first_in_checksum or second_in_checksum
                #edge case if two uncertain characters exist back to back

            pending_digit.clear()
            self.emitCharacter(character)
            symbols_emitted_count += 1
            last_confirmed_start = start
            if character in ("*", "#"):
                packet_open = character == "*"
                uncertain_characters_appended = 0
                symbols_emitted_count = 1
                max_uncertain_in_checksum = False
            


        while not self.stop_event.is_set():
            try:
                current_block = self.tone_queue.get(timeout=0.1)
            except Empty:
                continue

            block += 1
            if current_block is None:
                consecutive_silence += 1
                if active_character is not None:
                    if consecutive_silence * self.block_ms >= 20:
                        emit_confirmed(active_character, active_start)
                        active_character = None
                elif (
                    #self.mode == "timed" and
                    packet_open
                    #and pending_digit is None
                    and len(pending_digit) < 2
                    and candidate_character is not None
                    and candidate_character in "0123456789"
                    and candidate_count == 1
                    and last_gap_block == candidate_start - 1
                    and block == candidate_start + 1
                    and abs(
                        candidate_start - last_confirmed_start - ((len(pending_digit) + 1) * symbol_interval_blocks)
                        ) <= timing_tolerance_blocks
                ):
                    #pending_digit = candidate_character
                    pending_digit.append(candidate_character)


                last_gap_block = block
                candidate_character = None
                candidate_count = 0
                continue

            consecutive_silence = 0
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

    def inChecksum(self, symbols_emitted_count):
        if symbols_emitted_count <= 7:
            return False
        package_start = self.final_message.rfind("*")
        # Should always be 0, but in case in sees an extra digit...
        
        payload_digits = self.final_message[package_start + 5:package_start + 8]
        if len(payload_digits) == 3 and payload_digits.isdigit():
            payload_length = int(payload_digits)

            if symbols_emitted_count >= 8 + payload_length:
                if symbols_emitted_count < 13 + payload_length:
                    return True
                #suggestion:
                # should be a # then... so put candiddate character # 
                # else: candidate_character = "#"
            else:
                return False    
        else:
            return False
            #What if it gets the package length wrong?
            # it will not use errorCorrection for the whole route

#We need to be able to determine an error rate for the signal so different algorithms can be tested

        

