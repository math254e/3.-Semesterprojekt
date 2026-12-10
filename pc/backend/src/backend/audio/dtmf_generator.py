from dtmf import generate, parse
import sounddevice as sd
import numpy as np


DTMF_FREQUENCIES = {}

rows = ("123", "456", "789", "*0#")
low_frequencies = (697, 770, 852, 941)
high_frequencies = (1209, 1336, 1477)

for row, low in zip(rows, low_frequencies):
    for symbol, high in zip(row, high_frequencies):
        DTMF_FREQUENCIES[symbol] = (low, high)


class DTMFGenerator:
    def __init__(self):
        self.sample_rate = 44100
        self.tone_duration = 0.04   # 40 ms
        self.gap_duration = 0.04    # 40 ms

    def generate_tone(self, symbol: str) -> np.ndarray:
        low, high = DTMF_FREQUENCIES[symbol]

        sample_count = int(self.sample_rate * self.tone_duration)
        time = np.arange(sample_count) / self.sample_rate

        tone = (0.4 * np.sin(2 * np.pi * low * time) +  0.4 * np.sin(2 * np.pi * high * time))

        return tone.astype(np.float32)

    def transmit(self, packets: list[str]):
        if not packets:
            raise ValueError("Packets cannot be empty")

        gap_samples = int(self.sample_rate * self.gap_duration)
        gap = np.zeros(gap_samples, dtype=np.float32)

        signals = []

        for _ in range(2):
            for packet in packets:
                if not isinstance(packet, str):
                    raise ValueError("Each packet must be a string")
                if not packet.startswith("*") or not packet.endswith("#"):
                    raise ValueError("Each packet must start with '*' and end with '#'")

                for symbol in packet:
                    if symbol not in DTMF_FREQUENCIES:
                        raise ValueError(f"Unsupported DTMF symbol: {symbol}")

                parts = []
                for symbol in packet:
                    parts.append(self.generate_tone(symbol))
                    parts.append(gap)

                signals.append(np.concatenate(parts))
        with sd.OutputStream(samplerate=self.sample_rate, channels=1, dtype="float32") as stream:
            for signal in signals:
                stream.write(signal)
