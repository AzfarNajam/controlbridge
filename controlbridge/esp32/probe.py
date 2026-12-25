"""Wokwi timing probe for interrupt.py. Use as main.py with button bounce disabled."""
import json
from machine import Pin
from time import ticks_us, ticks_diff, sleep_ms

switch = Pin(18, Pin.IN, Pin.PULL_UP)
pending = False
down = up = checked = None
opened = False
seen = False
count = 0


def changed(pin):
    global pending, down, up
    now = ticks_us()
    if pin.value() == 0:
        down = now
    else:
        up = now
    pending = True


def emit(kind):
    print(json.dumps({"device": "esp32-lab", "lid_open": opened, "kind": kind}))


switch.irq(handler=changed, trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING)
last = ticks_us()
emit("sample")
while True:
    if pending:
        pending = False
        sleep_ms(30)
        current = switch.value() == 0
        if checked is None and down is not None:
            checked = ticks_us()
        if current != opened:
            opened = current
            seen = seen or opened
            emit("edge")
    if up is not None and checked is not None and not pending and not opened:
        count += 1
        print("TEST", count, ticks_diff(up, down), ticks_diff(checked, down), int(seen))
        down = up = checked = None
        seen = False
    if ticks_diff(ticks_us(), last) >= 2000000:
        last = ticks_us()
        emit("sample")
    sleep_ms(5)
