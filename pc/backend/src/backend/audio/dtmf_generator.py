from dtmf import generate, parse
import sounddevice as sd
import numpy as np


class DTMFGenerator:
    def __init__(self):
        # Initialize any necessary state or configuration for the DTMF generator
        pass

    def transmit(self, packets: list[str]):
        if not packets:
            raise ValueError("Packets cannot be empty")


        for packet in packets:
            if not isinstance(packet, str):
                raise ValueError("Each packet must be a string")
            if not packet.startswith("*") or not packet.endswith("#"):
                raise ValueError("Each packet must start with '*' and end with '#'")

            dtmf_signal = np.fromiter(generate(parse(packet), sample_rate=44_100), dtype=np.float32)
            dtmf_signal *= 0.8 / np.max(np.abs(dtmf_signal))
            sd.play(dtmf_signal, samplerate=44_100, blocking=True)

    def transmit_tone(self, symbol: str):
        if len(symbol) != 1 or symbol not in "0123456789ABCD*#":
            raise ValueError("Provide one DTMF symbol: 0–9, A–D, *, or #")

        dtmf_signal = np.fromiter(
            generate(parse(symbol), sample_rate=44_100),
            dtype=np.float32,
        )
        dtmf_signal *= 0.8 / np.max(np.abs(dtmf_signal))
        sd.play(dtmf_signal, samplerate=44_100, blocking=True)


