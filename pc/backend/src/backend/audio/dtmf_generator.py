from math import ceil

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
        self.sample_rate = 48000
        self.tone_duration = 0.04   # seconds
        self.gap_duration = 0.04    # seconds

    def generate_tone(self, symbol: str, *, duration: float | None = None) -> np.ndarray:
        low, high = DTMF_FREQUENCIES[symbol]

        duration = self.tone_duration if duration is None else duration
        sample_count = int(self.sample_rate * duration)
        time = np.arange(sample_count) / self.sample_rate

        tone = (0.4 * np.sin(2 * np.pi * low * time) +  0.4 * np.sin(2 * np.pi * high * time))

        return tone.astype(np.float32)

    def _play_signal(self, signal: np.ndarray) -> None:
        with sd.OutputStream(
            samplerate=self.sample_rate, channels=1, dtype="float32"
        ) as stream:
            # Give the device a buffer of silence to discard if it cuts playback short.
            tail_samples = ceil(stream.latency * self.sample_rate)
            stream.write(np.pad(signal, (0, tail_samples)))

    def _play_symbols(self, symbols: str) -> None:
        gap = np.zeros(int(self.sample_rate * self.gap_duration), dtype=np.float32)
        parts = []
        for symbol in symbols[:-1]:
            parts.extend((self.generate_tone(symbol), gap))

        # Allow two full 20 ms receiver blocks when the final tone starts mid-block.
        final_tone = self.generate_tone(symbols[-1], duration=self.tone_duration + 0.02)
        parts.extend((final_tone, gap))
        self._play_signal(np.concatenate(parts))

    def transmit(self, packets: list[str]):
        if not packets:
            raise ValueError("Packets cannot be empty")

        for packet in packets:
            if not isinstance(packet, str):
                raise ValueError("Each packet must be a string")
            if not packet.startswith("*") or not packet.endswith("#"):
                raise ValueError("Each packet must start with '*' and end with '#'")

            for symbol in packet:
                if symbol not in DTMF_FREQUENCIES:
                    raise ValueError(f"Unsupported DTMF symbol: {symbol}")

            self._play_symbols(packet)


if __name__ == "__main__":
    generator = DTMFGenerator()
    generator._play_symbols("123345637893*0#313233456789*0#12334569*0#")
