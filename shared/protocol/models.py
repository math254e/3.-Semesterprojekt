from dataclasses import dataclass
from enum import IntEnum

from .checksum import calculate_checksum


class PacketType(IntEnum):
    SINGLE = 1
    START = 2
    CONTINUE = 3
    END = 4
    DIRECTION = 5

@dataclass(frozen=True, slots=True)
class Packet:
    type: PacketType
    id: int
    payload: str

    @property
    def checksum(self) -> int:
        return calculate_checksum(self.type, self.id, self.payload)

    @property
    def length(self) -> int:
        return len(self.payload)

    @property
    def symbols(self) -> str:
        return (
            f"*"
            f"{self.type.value}"
            f"{self.id:03d}"
            f"{self.length:03d}"
            f"{self.payload}"
            f"{self.checksum:05d}"
            f"#"
        )
