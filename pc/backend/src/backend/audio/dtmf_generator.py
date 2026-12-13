import json
from time import monotonic

from dtmf import generate, parse
import sounddevice as sd
import numpy as np

from comtypes import CoInitialize, CoUninitialize
from pycaw.pycaw import AudioUtilities


DTMF_FREQUENCIES = {}

rows = ("123", "456", "789", "*0#")
low_frequencies = (697, 770, 852, 941)
high_frequencies = (1209, 1336, 1477)

for row, low in zip(rows, low_frequencies):
    for symbol, high in zip(row, high_frequencies):
        DTMF_FREQUENCIES[symbol] = (low, high)

def set_windows_volume(percent):
    CoInitialize()
    try:
        volume = AudioUtilities.GetSpeakers().EndpointVolume
        volume.SetMasterVolumeLevelScalar(percent / 100, None)
    finally:
        CoUninitialize()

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

        packet_pause = np.zeros(int(1.25 * self.sample_rate), dtype=np.float32)

        signals = []

        pause = np.zeros(int(self.sample_rate * 5), dtype=np.float32)

        signals = []

        #set windows volume to minimum level we want to collect

        #volume_levels = [1,2,5,10,20,30,40,60,80,100]

        volume_levels = [100,80,60,40,30,20,10,8,6] 
        #volume_levels = [60,40,30,20,10,5]
        #volume_levels = [3,6,10,20,30,40,60,80,100]

        started = monotonic()
        for volume_level in volume_levels:

            signals = []
            set_windows_volume(volume_level)

            for _ in range(3):

                signals.append(pause)
                for packet_index, packet in enumerate(packets):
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
                for i, signal in enumerate(signals):
                    repetition, offset = divmod(i, len(packets) + 1)
                    if offset == 1:
                        trial = {
                            "volume_percent": volume_level,
                            "repeat": repetition + 1,
                            "elapsed_seconds": monotonic() - started,
                            "duration_seconds": sum(map(len, signals[i:i + len(packets)])) / self.sample_rate,
                            "packets": packets,
                        }
                        print(f"DTMF_TRIAL {json.dumps(trial)}", flush=True)
                    stream.write(signal)
