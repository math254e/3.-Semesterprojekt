import numpy as np


def antiAliasingsFilter(t, y):
    y = y+1
    return (t, y)
