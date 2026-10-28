#!/usr/bin/env python

import rclpy
from rb3_package.movement import Movement
import time


def main():
    move = Movement()
    move.move(0.22, 0.)
    time.sleep(1)
    move.move(0.,0.)








if __name__ == "__main__":
    main()