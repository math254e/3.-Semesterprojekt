from threading import Event, Thread
from queue import Empty, Queue
from pathlib import Path
from time import sleep
import sys


import rclpy
from rclpy.node import Node

from .protocol.decoder import ProtocolDecoder

from .audio.audio.audioRecorder import AudioRecorder
from .audio.audio.dtmfDecoder import dtmfDecoder
from .audio.audio.toneTracker import toneTracker

from .movement import movement
from rclpy.signals import SignalHandlerOptions 


class RobotNode(Node):
    def __init__(self):
        super().__init__("robot_controller")

        self.symbol_queue = Queue()
        self.route_queue = Queue()

        self.audio_queue = Queue(maxsize=100)
        self.tone_queue = Queue(maxsize=100)

        self.stop_event = Event()

        audio_block_ms = 10
        self.recorder = AudioRecorder(self.audio_queue, self.stop_event, block_ms=audio_block_ms, device="USB Audio Device") #Makes objects for both classes initialized
        #self.dtmf_decoder = dtmfDecoder(self.audio_queue, self.tone_queue, self.stop_event) #With both objects, audio_queue and stop_event
        
        self.dtmf_decoder = dtmfDecoder(
            self.audio_queue,
            self.tone_queue,
            self.stop_event,
            silence_rms=0.014,
            processing_method="goertzel",
            filter_type=None,
            calibrated_filter=None,
            signal_strength_analysis=(0.02, 0.16),
        )


        
        self.tracker = toneTracker(self.tone_queue, self.symbol_queue, self.stop_event, mode="character_correction", block_ms=audio_block_ms)

        self.audio_worker = Thread(target=self.recorder.run) #Creates thread objects and specifies which
        self.dtmf_decoder_worker = Thread(target=self.dtmf_decoder.run) #objects and what methods these threds should run
        self.tone_worker = Thread(target=self.tracker.run)

        #for testing
#        self.route_queue.put(("direction", 0)) #47.124 31.4

#        self.route_queue.put(("waypoint", (2, 0)))
#        self.route_queue.put(("waypoint", (2, 1)))
#        self.route_queue.put(("waypoint", (1, 1)))
#        self.route_queue.put(("waypoint", (0, 1)))
#        self.route_queue.put(("waypoint", (0, 0)))
#        self.route_queue.put(("waypoint", (0, 1)))
#        self.route_queue.put(("waypoint", (1, 1)))
#        self.route_queue.put(("waypoint", (2, 1)))
#        self.route_queue.put(("waypoint", (2, 0)))
#        self.route_queue.put(("waypoint", (2.0001, 0)))

#        self.route_queue.put(("end", None))

        self.decoder = ProtocolDecoder()
        #self.movement = movement(self, self.route_queue)

        

        self.decoder_worker = Thread(target=self.decoder.decoder_worker, args=(self.symbol_queue, self.route_queue))
        self.decoder_worker.start()

        self.dtmf_decoder_worker.start()
        self.audio_worker.start()
        self.tone_worker.start()



    def stop_workers(self):
        self.stop_event.set()
        self.audio_worker.join()
        self.dtmf_decoder_worker.join()
        self.tone_worker.join()

        self.symbol_queue.put(None)
        self.decoder_worker.join()
        self.route_queue.put(None)
        #self.movement_worker.join()

def main():
    rclpy.init(signal_handler_options = SignalHandlerOptions.NO)
    node = RobotNode()

    try:
        rclpy.spin(node)
    finally:
        #node.movement.stop()
        node.stop_workers()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
