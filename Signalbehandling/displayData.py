import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

print("Signal Display Program")


def displayFunction(t,y):
    plt.plot(t,y)
    plt.ylabel("Signal")
    plt.xlabel("Time[s]")
    plt.title("Signal In Time Domain")
    plt.show()

def displayDataFile(datafile):
    data_path = Path(__file__).with_name("data") / datafile
    data = np.loadtxt(data_path)
    t_data = data[:, 0]
    y_data = data[:, 1]
    displayFunction(t_data, y_data)









