from audioRecorder import startRecording
from displayData import displayFunction
from processing import processSignal
from processing import interpretSignal

import numpy as np

from pathlib import Path
import sys

backend_src = Path(__file__).resolve().parents[1] / "pc" / "backend" / "src"
sys.path.insert(0, str(backend_src))

from backend.audio.dtmf_generator import DTMFGenerator  # type: ignore[reportMissingImports]

import sounddevice as sd
from dtmf import generate, parse

print("INITIATING VARIABLES")

sampleTime = 8

fs = 48000

print("PROGRAM STARTED")

'''
generator = DTMFGenerator()
generator.transmit_tone("3")
#generator.transmit(["1"])

audioSample = startRecording(sampleTime, fs)

'''

# Prepare the recording interval, with a tone starting after 0.25 s.
tone = np.fromiter(
    generate(parse("3"), sample_rate=fs),
    dtype=np.float32,
)
tone *= 0.8 / np.max(np.abs(tone))

output = np.zeros(int(sampleTime * fs), dtype=np.float32)
start = int(0.25 * fs)
length = min(len(tone), len(output) - start)
output[start:start + length] = tone[:length]

# Keep microphone capture independent of the tone playback stream.
import threading

recordingDone = threading.Event()
recordedAudio = np.zeros((len(output), 1), dtype=np.float32)
streamPosition = 0
streamProblems = []

def audioCallback(indata, frames, timing, status):
    global streamPosition
    if status:
        streamProblems.append(str(status))
    count = min(frames, len(output) - streamPosition)
    if count:
        end = streamPosition + count
        recordedAudio[streamPosition:end] = indata[:count]
        streamPosition = end
    if streamPosition >= len(output):
        raise sd.CallbackStop

input("Press Enter when ready to record for 8 seconds...")
with sd.InputStream(
    samplerate=fs,
    channels=1,
    dtype="float32",
    latency="high",
    callback=audioCallback,
    finished_callback=recordingDone.set,
):
    print(f"RECORDING NOW for {sampleTime} seconds. Start counting.", flush=True)
    # Explicit output streams do not stop the independent input stream.
    with sd.OutputStream(
        samplerate=fs, channels=1, dtype="float32", latency="high"
    ) as speaker:
        underflow = speaker.write(output.reshape(-1, 1))
        if underflow:
            streamProblems.append("Output underflow")
    if not recordingDone.wait(sampleTime + 10):
        raise RuntimeError("Audio stream did not finish recording.")

if streamPosition != len(recordedAudio):
    raise RuntimeError(
        f"Incomplete recording: captured {streamPosition} of {len(recordedAudio)} samples."
    )

audioSample = recordedAudio[:, 0].copy()
print(f"Finished. Captured {streamPosition / fs:.2f} seconds.")
if streamProblems:
    raise RuntimeError("Audio capture/playback errors: " + "; ".join(streamProblems))

peak = np.max(np.abs(audioSample))
print(f"Recorded peak amplitude: {peak:.6f}")
if peak > 0:
    input("Press Enter to hear the unmodified recording...")
    sd.play(audioSample, samplerate=fs, blocking=True)
else:
    print("The recording is completely silent.")

t = np.arange(len(audioSample)) / fs

frequencies, amplitudes = processSignal(t, audioSample, fs)



approvedFrequencies = interpretSignal(frequencies, amplitudes)

for approvedFrequency in approvedFrequencies:
    print(approvedFrequency)


    # .\.venv312\Scripts\Activate.ps1

displayFunction(frequencies, amplitudes, "DTMF Frequency Spectrum", False)
displayFunction(t, audioSample, "Audio Sample", True)
