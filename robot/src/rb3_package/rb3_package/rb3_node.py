from threading import Thread
from queue import Queue

import rclpy
from rclpy.node import Node

from .protocol.decoder import ProtocolDecoder


class RobotNode(Node):
    def __init__(self):
        super().__init__("robot_controller")

        self.symbol_queue = Queue()
        self.route_queue = Queue()

        #self.signal_processor = SignalProcessing()
        self.decoder = ProtocolDecoder()
        #self.movement = MovementController()

        #self.signal_worker = Thread(target=self.signal_processor.signal_worker, args=(self.symbol_queue,))
        #self.signal_worker.start()

        self.decoder_worker = Thread(target=self.decoder.decoder_worker, args=(self.symbol_queue, self.route_queue))
        self.decoder_worker.start()

        #self.movement_worker = Thread(target=self.movement.movement_worker, args=(self.route_queue,))
        #self.movement_worker.start()


    def stop_workers(self):
        #self.signal_worker.join()
        self.symbol_queue.put(None)
        self.decoder_worker.join()
        self.route_queue.put(None)
        #self.movement_worker.join()

def main():
    rclpy.init()
    node = RobotNode()

    try:
        rclpy.spin(node)
    finally:
        node.stop_workers()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
