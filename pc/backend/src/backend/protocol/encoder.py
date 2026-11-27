from protocol import Packet, PacketType

class ProtocolEncoder:
    def __init__(self):
        # Initialize any necessary state or configuration for the encoder
        pass

    def encode(self, data: list[tuple[int, int]], direction: int) -> list[str]:
        if not data:
            raise ValueError("Data cannot be empty")
        if not isinstance(direction, int):
            raise ValueError("Direction must be an integer")

        waypoints: list[str] = []

        for item in data:
            if not isinstance(item, tuple) or len(item) != 2:
                raise ValueError("Each item in data must be a tuple of two integers")
            if not all(type(coordinate) is int for coordinate in item):
                raise ValueError("Both elements of each tuple must be integers")

            # Check coordinate limits
            x, y = item
            if not (0 <= x <= 999 and 0 <= y <= 999):
                raise ValueError("Coordinates must be between 0 and 999")

            # Encode each axis as three decimal digits, including leading zeroes.
            waypoints.append(f"{x:03d}{y:03d}")

        packets: list[str] = []
        direction_packet = Packet(type=PacketType.DIRECTION, id=1, payload=str(direction))
        packets.append(direction_packet.symbols)

        # if less than 4 waypoints, create a single packet with type SINGLE
        if len(waypoints) <= 3:
            packet = Packet(
                type=PacketType.SINGLE,
                id=len(packets) + 1,  # Packet ID starts from 1 and increments
                payload="".join(waypoints),
            )
            packets.append(packet.symbols)
            return packets

        # split waypoints into payloads of max 3 waypoints each
        payloads: list[list[str]] = [
            waypoints[i : i + 3] for i in range(0, len(waypoints), 3)
        ]

        # set first waypoint packet type to START, last packet type to END, and all others to CONTINUE
        for i, payload in enumerate(payloads):
            if i == 0:
                packet_type = PacketType.START
            elif i == len(payloads) - 1:
                packet_type = PacketType.END
            else:
                packet_type = PacketType.CONTINUE

            # Create a Packet object for each payload
            packet = Packet(
                type=packet_type,
                id=len(packets) + 1,  # Packet ID starts from 1 and increments
                payload="".join(payload),
            )
            packets.append(packet.symbols)

        return packets

