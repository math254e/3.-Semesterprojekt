import sounddevice as sd
import numpy as np
from displayData import displayFunction

fs = 48000       # Sampling frequency (Hz)
duration = 2     # Recording duration (seconds)

def startRecording(time_in = 2, sf_in = 48000):

    audio = sd.rec(
    int(time_in * sf_in),
    samplerate=sf_in,
    channels=1
    )

    print("Recording...")

    sd.wait()  # Wait for recording to finish

    print("Stopped recording...")

    audio = audio.flatten()

    return audio


if __name__ == "__main__":
    print("Recording...")

    audio = startRecording(duration, fs)

    print("Recording finished!")
    print(audio)

    time = np.arange(audio.size) / fs
    displayFunction(time, audio, title="Recorded Audio", block=True)

