import numpy as np
from pathlib import Path

from displayData import displayTimeSignal

print("Signal Processing Program")

# - - - - - - - - Signal Function - - - - - - - -

def signal(t):
    return np.sin(2*np.pi*5*t) + 0.5*np.sin(2*np.pi*20*t)

# - - - - - - - - Adding Noise - - - - - - - -

noise_std = 0.1

# - - - - - - - - Sampling - - - - - - - -

fs = 1000          # Sampling frequency [Hz]
N = 1000           # Number of samples

t = np.arange(N) / fs
noise = np.random.normal(0, noise_std, N)
y = signal(t) + noise

# - - - - - - - - Save Signal - - - - - - - -

# Get project directory
project_dir = Path(__file__).resolve().parent

# Create data directory if needed
data_dir = project_dir / "data"
data_dir.mkdir(parents=True, exist_ok=True)

# Specify the next available filename
file_number = 1
while (data_dir / f"data{file_number}.txt").exists():
    file_number += 1
datafile1 = data_dir / f"data{file_number}.txt"

# Combine time and signal into two columns
data = np.column_stack((t, y))

# Save data
np.savetxt(datafile1, data, fmt="%.6f")

print(f"Signal saved to: {datafile1}")

# - - - - - - - - Load Signal - - - - - - - -

data = np.loadtxt(datafile1)

t_data = data[:, 0]
y_data = data[:, 1]

# Display loaded signal
displayTimeSignal(t_data, y_data)
