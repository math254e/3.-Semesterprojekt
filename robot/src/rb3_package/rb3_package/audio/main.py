from pathlib import Path
from queue import Empty, Queue
from time import sleep
from threading import Event, Thread
import sys

from errorDetector import compare_details

# Locate the existing backend and shared protocol when running this file directly.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "pc" / "backend" / "src"))
sys.path.insert(0, str(PROJECT_ROOT / "shared"))

from backend.audio.dtmf_generator import DTMFGenerator
from backend.protocol.encoder import ProtocolEncoder

from audio.audioRecorder import AudioRecorder
from audio.dtmfDecoder import dtmfDecoder
from audio.toneTracker import toneTracker


r'''
$env:VIRTUAL_ENV = (Resolve-Path '..\Signalbehandling\.venv312').Path
$env:Path = "$env:VIRTUAL_ENV\Scripts;$env:Path"

python -c "import sys; print(sys.executable); import dtmf; print('dtmf imported successfully')"
python main.py
'''

def main():
    print("Program Started Successfully!")

    audio_queue = Queue(maxsize=10) #Creates the basic shared Queue object audio_queue between
                                    #audioRecorder and dtmfDecoder of frequencies
    tone_queue = Queue(maxsize=20) #Creates the basic shared Queue object audio_queue between
                                    #dtmfDecoder and toneTracker of characters
    stop_event = Event()

    character_queue = Queue()

    recorder = AudioRecorder(audio_queue, stop_event) #Makes objects for both classes initialized
    decoder = dtmfDecoder(audio_queue, tone_queue, stop_event) #With both objects, audio_queue and stop_event
    tracker = toneTracker(tone_queue, character_queue, stop_event)

    audio_thread = Thread(target=recorder.run) #Creates thread objects and specifies which
    decoder_thread = Thread(target=decoder.run) #objects and what methods these threds should run
    tone_thread = Thread(target=tracker.run)

    

    decoder_thread.start()
    audio_thread.start()
    tone_thread.start()

    try:
        #wait(timeout=0.1)
        while not stop_event.is_set():
            try:
                newCharacter = character_queue.get(timeout=0.1)
            except Empty:
                continue
        
            print(newCharacter)


    except KeyboardInterrupt:
        print("Stopping...")
    finally:
        stop_event.set()
        audio_thread.join()
        decoder_thread.join()
        tone_thread.join()

    if recorder.error is not None:
        print("Recording failed:", recorder.error)

        return

    if "--noise-only" in sys.argv[1:]:
        status = "FAIL" if received else "PASS"
        print(f"Noise-only test {status} | False detections {len(received)}")
        
        return


    received = tracker.getFinalMessage()
    print("FINALE MESSAGE: ", received)
    expected = "123345637893*0#313233456789*0#12334569*0#"
    #*112233445566778899***000###111222333456789*0#1234555556789*0#111111111

    result = compare_details(expected, received)
    print(f"Character error rate {result.error_rate:.2f}% ({result.errors} errors / {result.sent_count} sent)")
    print(f"Wrong {result.wrong} | Missing {result.missing} | Extra {result.extra}")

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
