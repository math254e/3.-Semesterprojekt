
from .models import Packet, PacketType



class ProtocolEncoder:
    def __init__(self):
        # Initialize any necessary state or configuration for the encoder
        pass

    def encode(self, data: list[tuple[int, int]]) -> list[Packet]:
        if not data:
            raise ValueError("Data cannot be empty")

        waypoints: list[str] = []

        for item in data:
            if not isinstance(item, tuple) or len(item) != 2:
                raise ValueError("Each item in data must be a tuple of two integers")
            if not all(type(coordinate) is int for coordinate in item):
                raise ValueError("Both elements of each tuple must be integers")

            # Check the configured grid bounds.
            x, y = item
            if not (0 <= x <= 5) or not (0 <= y <= 6):
                raise ValueError(
                    "X must be in the range 0-5 and Y must be in the range 0-6"
                )

            # Encode each axis as three decimal digits, including leading zeroes.
            waypoints.append(f"{x:03d}{y:03d}")

        # if less than 4 waypoints, create a single packet with type SINGLE
        if len(waypoints) <= 3:
            packet = Packet(
                type=PacketType.SINGLE,
                id=1,  # Packet ID starts from 1
                payload="".join(waypoints),
            )
            return [packet]

        

        # split waypoints into payloads of max 3 waypoints each
        payloads: list[list[str]] = [
            waypoints[i : i + 3] for i in range(0, len(waypoints), 3)
        ]


        # set first packet type to START, last packet type to END, and all others to CONTINUE
        packets: list[Packet] = []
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
                id=i + 1,  # Packet ID starts from 1
                payload="".join(payload),
            )
            packets.append(packet)


        return packets

