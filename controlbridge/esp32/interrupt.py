"""Run as main.py with the original ESP32 GPIO 18 circuit."""
import json


def main():
    from machine import Pin
    from time import ticks_ms, ticks_diff, sleep_ms

    switch = Pin(18, Pin.IN, Pin.PULL_UP)
    pending = False

    def changed(pin):
        nonlocal pending
        pending = True

    switch.irq(handler=changed, trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING)
    opened = switch.value() == 0

    def emit(kind):
        print(json.dumps({"device": "esp32-lab", "lid_open": opened, "kind": kind}))

    emit("sample")
    last = ticks_ms()
    while True:
        if pending:
            pending = False
            sleep_ms(30)
            current = switch.value() == 0
            if current != opened:
                opened = current
                emit("edge")
        if ticks_diff(ticks_ms(), last) >= 2000:
            last = ticks_ms()
            emit("sample")
        sleep_ms(5)


if __name__ == "__main__":
    main()
