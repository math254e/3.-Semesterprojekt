from queue import Queue
from threading import Event

import sounddevice as sd


class AudioRecorder:
    def __init__(self,
        audio_queue: Queue,
        stop_event: Event,
        sample_rate: int = 48000,
        block_ms: int = 20,
        device: int | str | None = None,
    ):
        self.audio_queue = audio_queue
        self.stop_event = stop_event
        self.sample_rate = sample_rate
        self.block_size = sample_rate * block_ms // 1000
        self.device = device
        self.error: Exception | None = None

    def run(self):
        try:
            if self.stop_event.is_set():
                return

            with sd.InputStream(
                samplerate=self.sample_rate,
                blocksize=self.block_size,
                channels=1,
                dtype="float32",
                device=self.device,
            ) as stream:
                while not self.stop_event.is_set():
                    data, _ = stream.read(self.block_size)
                    self.audio_queue.put_nowait(data[:, 0].copy())
        except Exception as exc:
            self.error = exc
            self.stop_event.set()





