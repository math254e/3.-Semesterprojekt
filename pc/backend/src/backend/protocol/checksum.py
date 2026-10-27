def calculate_checksum(type: int, id: int, payload: str) -> int:

    checksum_input = (
        f"{int(type)}{id:03d}{len(payload):03d}{payload}"
    ).encode("ascii")

    crc = 0xFFFF
    for byte in checksum_input:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF

    return crc
