from protocol import Packet, PacketType
from queue import Queue
from bisect import insort

Route = list[tuple[int, int]]

class ProtocolDecoder:
    def __init__(self) -> None:
        self.buffer = ""
        self.received_packets: list[Packet] = []
        self.received_packet_ids: list[int] = []

    def decoder_worker(self, symbol_queue: Queue[str | None], route_queue: Queue[Route]) -> None:

        while True:
            chunk = symbol_queue.get()  # waits until a chunk arrives
            if chunk is None:          # shutdown signal
                break
            self.feed(chunk)

            if self.check_end_condition():
                route = self.build_route()
                # we place route later then we know where to pass it to
                print("Full route received. start moving the robot.")
                print(f"Route: {route}")
                route_queue.put(route)
                break

    def build_route(self):
        packets: list[Packet] = []
        route: Route = []

        # sort out packets not of type SINGLE, START, CONTINUE, END
        for packet in self.received_packets:
            if packet.type == PacketType.SINGLE:
                packets = [packet]
                break
            if packet.type in (PacketType.START, PacketType.CONTINUE, PacketType.END):
                insort(packets, packet, key=lambda p: p.id)

        # convert to route list
        for packet in packets:
            payload = packet.payload
            for i in range(0, len(payload), 6):
                x = int(payload[i:i + 3])
                y = int(payload[i + 3:i + 6])
                route.append((x, y))

        return route

    def check_end_condition(self) -> bool:
        if not self.received_packets:
            return False

        end_packet_id = None

        # Check if any packet is END type
        for packet in self.received_packets:
            if packet.type == PacketType.SINGLE:
                return True
            if packet.type == PacketType.END:
                end_packet_id = packet.id
                break

        if end_packet_id is None:
            return False

        if end_packet_id < 1:
            return False

        packets_needed: list[bool] = [False] * end_packet_id
        for packet in self.received_packets:
            if not 1 <= packet.id <= end_packet_id:
                continue
            packets_needed[packet.id - 1] = True

        if all(packets_needed):
            return True
        else:
            return False
        

    def feed(self, chunk: str):
        if not isinstance(chunk, str):
            raise ValueError("Chunk must be a string")
        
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
            self.buffer = self.buffer[end_idx + 1:]

            try:
                packet = self.decode(packet_str)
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

            self.received_packet_ids.append(packet.id)
            insort(self.received_packets, packet, key=lambda p: p.id)


    def decode(self, packet_str: str) -> Packet:
        if not isinstance(packet_str, str):
            raise ValueError("Packet is not a string")
        if not packet_str.startswith("*") and not packet_str.endswith("#"):
            raise ValueError("Packet does not contain start and end markers")
        if not packet_str.startswith("*"):
            raise ValueError("Packet does not contain start marker")
        if not packet_str.endswith("#"):
            raise ValueError("Packet does not contain end marker")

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
