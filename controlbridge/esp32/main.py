"""Synthetic ESP32 enclosure switch. Run as main.py in MicroPython."""
import json


def sample(pin):
    return json.dumps({"device": "esp32-lab", "lid_open": pin.value() == 0})


def main():
    from machine import Pin
    from time import sleep
    switch = Pin(18, Pin.IN, Pin.PULL_UP)
    while True:
        print(sample(switch))
        sleep(2)


if __name__ == "__main__":
    main()
