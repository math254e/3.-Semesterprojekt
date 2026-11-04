from pathlib import Path
from queue import Empty, Queue
from time import sleep
from threading import Event, Thread
import sys

# Locate the existing backend and shared protocol when running this file directly.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "pc" / "backend" / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "shared"))

from backend.audio.dtmf_generator import DTMFGenerator
from backend.protocol.encoder import ProtocolEncoder

from audio.audioRecorder import AudioRecorder

r'''
$env:VIRTUAL_ENV = (Resolve-Path '..\Signalbehandling\.venv312').Path
$env:Path = "$env:VIRTUAL_ENV\Scripts;$env:Path"

python -c "import sys; print(sys.executable); import dtmf; print('dtmf imported successfully')"
python main.py
'''

def main():
    """Entry point for the threading system."""
    print("Program Started Successfully!")

    audio_queue = Queue()
    stop_event = Event()
    recorder = AudioRecorder(audio_queue, stop_event)

    worker = Thread(target=recorder.run)
    worker.start()

    sleep(2)
    stop_event.set()
    worker.join()

    if recorder.error is not None:
        print("Recording failed:", recorder.error)
        return

    try:
        samples = audio_queue.get(timeout = 1)
        print("Captured block", samples.shape, samples.dtype)
        print("Sample values:", samples[:10])
    except Empty:
        print("No audio block was captured")

if __name__ == "__main__":
    main()

#Audio Test
r"""
def main():
    
    print("Program Started Successfully!")

    audio_queue = Queue()
    stop_event = Event()
    recorder = AudioRecorder(audio_queue, stop_event)

    worker = Thread(target=recorder.run)
    worker.start()

    sleep(2)
    stop_event.set()
    worker.join()

    if recorder.error is not None:
        print("Recording failed:", recorder.error)
        return

    try:
        samples = audio_queue.get(timeout = 1)
        print("Captured block", samples.shape, samples.dtype)
        print("Sample values:", samples[:10])
    except Empty:
        print("No audio block was captured")

if __name__ == "__main__":
    main()
"""