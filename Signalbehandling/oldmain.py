import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

from displayData import displayFunction
from displayData import displayDataFile
from displayData import readDataFile 

from antiAliasingsFilter import antiAliasingsFilter

print("Signal Processing Program")

time_data, signal_data = readDataFile("data2.txt")
print(f"Loaded {signal_data.size} samples")

#displayDataFile("data2.txt")

print("Before AntiAliazingsFilter: \n")
displayFunction(time_data, signal_data, "Before AntiAliazingsFilter")


time_data, signal_data = antiAliasingsFilter(time_data, signal_data)

print("After AntiAliazingsFilter: \n")
displayFunction(time_data, signal_data, "After AntiAliazingsFilter", True)
