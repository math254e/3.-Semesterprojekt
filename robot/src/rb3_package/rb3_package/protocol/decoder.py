from protocol import Packet, PacketType
from queue import Queue
from bisect import insort
from itertools import product
from typing import Literal

RouteItem = (
    tuple[Literal["direction"], int]
    | tuple[Literal["waypoint"], tuple[int, int]]
    | tuple[Literal["end"], None]
)

class ProtocolDecoder:
    def __init__(self) -> None:
        self.buffer = ""
        self.received_packets: list[Packet] = []
        self.received_packet_ids: list[int] = []
        self.last_processed_packet_id: int = 0
        self.corrected_packets = 0

    def decoder_worker(self, symbol_queue: Queue[str | None], route_queue: Queue[RouteItem]) -> None:

        while True:
            chunk = symbol_queue.get()  # waits until a chunk arrives
            if chunk is None:          # shutdown signal
                break
            self.feed(chunk)
            self.build_route(route_queue)
            

    def build_route(self, route_queue: Queue[RouteItem]) -> None:
        for packet in self.received_packets:
            if packet.id == self.last_processed_packet_id + 1:
                if packet.type == PacketType.DIRECTION:
                    route_queue.put(("direction", int(packet.payload)))
                elif packet.type in (PacketType.SINGLE, PacketType.START, PacketType.CONTINUE, PacketType.END):
                    for i in range(0, len(packet.payload), 6):
                        x = int(packet.payload[i:i + 3])
                        y = int(packet.payload[i + 3:i + 6])
                        route_queue.put(("waypoint", (x, y)))

                    if packet.type in (PacketType.SINGLE, PacketType.END):
                        route_queue.put(("end", None))
                            
                self.last_processed_packet_id = packet.id
        

    def feed(self, chunk: str):
        if not isinstance(chunk, str):
            raise ValueError("Chunk must be a string")

        print(f"SYMBOL {chunk!r}")
        
        self.buffer += chunk

        while True:
            start_idx = self.buffer.find("*")

            # discard all if no start marker.
            if start_idx == -1:
                self.buffer = ""
                break
            elif start_idx > 0:   # Discard anything before the packet start.
                self.buffer = self.buffer[start_idx:]

            end_idx = self.buffer.find("#", 1)
            next_packet_idx = self.buffer.find("*", 1)

            # end if no end marker.
            if end_idx == -1:
                if next_packet_idx == -1:
                    break

                self.buffer = self.buffer[next_packet_idx:]
                break
            elif next_packet_idx != -1 and (next_packet_idx < end_idx):
                print(f"Dropping invalid packet {self.buffer[:next_packet_idx]!r}: New packet starts before the end of the current packet.")
                self.buffer = self.buffer[next_packet_idx:]
                continue

            packet_str = self.buffer[:end_idx + 1]

            print(f"RECEIVED {packet_str}")

            self.buffer = self.buffer[end_idx + 1:]

            try:
                packet = self.error_correction(packet_str)
            except ValueError as e:
                print(f"Dropping invalid packet {packet_str!r}: {e}")
                continue

            if packet.id in self.received_packet_ids:
                print(f"Duplicate packet received: {packet.id}, ignoring.")
                continue

            if packet.type in (PacketType.SINGLE, PacketType.START, PacketType.CONTINUE, PacketType.END):
                if len(packet.payload) % 6 != 0:
                    print(f"Dropping invalid waypoint packet {packet_str!r}: Payload length is not a multiple of 6.")
                    continue

                if not all(c.isdigit() for c in packet.payload):
                    print(f"Dropping invalid waypoint packet {packet_str!r}: Payload contains non-digit characters.")
                    continue

            self.received_packet_ids.append(packet.id)
            if "?" in packet_str:

                for position, (before, after) in enumerate(zip(packet_str, packet.symbols)):
                    if before != after:
                        print(f"CORRECTION packet={packet.id} position={position} {before}->{after}")

                self.corrected_packets += 1
                print(f"CORRECTED packet={packet.id} corrected_digits={packet_str.count('?')}")
                print(f"Received:  {packet_str}")
                print(f"Corrected: {packet.symbols}")
            insort(self.received_packets, packet, key=lambda p: p.id)

            print ("ACCEPTED PACKET", packet)

    def decode(self, packet_str: str) -> Packet:
        if not isinstance(packet_str, str):
            raise ValueError("Packet is not a string")
        if not packet_str.startswith("*") and not packet_str.endswith("#"):
            raise ValueError("Packet does not contain start and end markers")
        if not packet_str.startswith("*"):
            raise ValueError("Packet does not contain start marker")
        if not packet_str.endswith("#"):
            raise ValueError("Packet does not contain end marker")
        if not all(c.isdigit() for c in packet_str[1:-1]):
            raise ValueError("Packet contains non-digit characters")

        payload_length = int(packet_str[5:8])
        checksum_idx = 8 + payload_length
        packet_length = 8 + payload_length + 6

        if len(packet_str) != packet_length:
            raise ValueError("Packet length does not match the length specified")

        packet = Packet(type=PacketType(int(packet_str[1])), 
                        id=int(packet_str[2:5]), 
                        payload=packet_str[8:8 + payload_length])

        # Validate checksum
        if packet.checksum != int(packet_str[checksum_idx:checksum_idx + 5]):
            raise ValueError("Checksum does not match")

        return packet

    def error_correction(self, packet_str: str) -> Packet:

        positions = [i for i, char in enumerate(packet_str) if char == "?"]

        if len(positions) == 0:
            return self.decode(packet_str)
        if len(positions) > 2:
            raise ValueError("Error correction failed: Too many errors to correct")
        if packet_str[-6:-1].count("?") > 1:
            raise ValueError("Error correction failed: Cannot correct more than one missing CRC digit")
        
        matches = []

        for digits in product("0123456789", repeat=len(positions)):
            candidate = list(packet_str)

            for position, digit in zip(positions, digits):
                candidate[position] = digit

            candidate = "".join(candidate)

            try:
                packet = self.decode(candidate)
            except ValueError:
                continue

            matches.append(packet)
            if len(matches) > 1:
                raise ValueError("Error correction failed: Multiple valid candidates")

        if not matches:
            raise ValueError("Error correction failed: No valid candidates")
        
        return matches[0]
