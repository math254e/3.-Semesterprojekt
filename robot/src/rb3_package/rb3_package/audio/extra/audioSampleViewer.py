"""Standalone sample viewer; run with --demo or capture the default microphone."""
import argparse

import matplotlib.pyplot as plt
import numpy as np


class AudioSampleViewer:
    def __init__(self, sample_rate=48000):
        if sample_rate <= 0:
            raise ValueError("sample_rate must be positive")
        self.sample_rate = sample_rate

    def show(self, samples):
        """Plot one mono window using the decoder's exact FFT calculations."""
        samples = np.asarray(samples, dtype=float)
        if samples.ndim == 2 and samples.shape[1] == 1:
            samples = samples[:, 0]
        if samples.ndim != 1 or samples.size < 2 or not np.isfinite(samples).all():
            raise ValueError("Provide at least two finite mono samples")
        sample_count = len(samples)
        spectrum = np.fft.rfft(samples)
        frequencies = np.fft.rfftfreq(sample_count, d=1 / self.sample_rate)
        amplitudes = 2 * np.abs(spectrum) / sample_count
        times_ms = np.arange(sample_count) / self.sample_rate * 1000
        spacing = frequencies[1] - frequencies[0]
        print(f"{sample_count} samples at {self.sample_rate} samples/second")
        print(f"Window: {sample_count / self.sample_rate * 1000:g} ms")
        print("Actual frequencies array near 770 Hz:")
        print(frequencies[(frequencies >= 700) & (frequencies <= 825)])
        print(f"frequencies[1] - frequencies[0] = {spacing:g} Hz")
        figure, axes = plt.subplots(2, 1, figsize=(10, 7), constrained_layout=True)
        figure.suptitle(f"{sample_count} samples | {spacing:g} Hz FFT bin spacing")
        axes[0].plot(times_ms, samples, ".-", markersize=2, linewidth=0.5)
        axes[0].set(xlabel="Time (ms)", ylabel="Sample amplitude", title="Recorded samples")
        axes[1].stem(frequencies, amplitudes, basefmt=" ")
        axes[1].set(xlim=(600, 1600), xlabel="Frequency (Hz)", ylabel="FFT amplitude",
                    title="Actual FFT entries: one dot per bin (DTMF region)")
        for target in (770, 1477):
            axes[1].axvspan(target - 15, target + 15, alpha=0.12, color="tab:orange")
            axes[1].axvline(target, linestyle="--", color="tab:orange",
                            label=f"Expected {target} Hz, shaded range +/-15 Hz")
        axes[1].legend()
        plt.show()
        return figure, axes


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="Use synthetic 770 + 1477 Hz tones")
    parser.add_argument("--milliseconds", type=float, default=40, help="Audio window duration")
    args = parser.parse_args()
    viewer = AudioSampleViewer()
    count = round(viewer.sample_rate * args.milliseconds / 1000)
    if count < 2:
        parser.error("Window must contain at least two samples")
    if args.demo:
        time = np.arange(count) / viewer.sample_rate
        samples = 0.4 * (np.sin(2 * np.pi * 770 * time) + np.sin(2 * np.pi * 1477 * time))
    else:
        import sounddevice as sd

        print("Recording one window from the default microphone...")
        samples = sd.rec(count, samplerate=viewer.sample_rate, channels=1, dtype="float32")
        sd.wait()
    viewer.show(samples)
