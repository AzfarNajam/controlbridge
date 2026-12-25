"""Wokwi timing probe for interrupt.py. Use as main.py with button bounce disabled."""
import json
from machine import Pin, Timer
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
# Drive GPIO 18 through a separate GPIO instead of browser-timed clicks.
drive = Pin(19, Pin.OUT, value=1)
release = Timer(1)
period = Timer(0)
widths = (10, 20, 30, 50, 100) * 5
index = 0


def finish(timer):
    drive.value(1)


def press(timer):
    global index
    if index == len(widths):
        timer.deinit()
        return
    width = widths[index]
    index += 1
    drive.value(0)
    release.init(mode=Timer.ONE_SHOT, period=width, callback=finish)


period.init(period=257, mode=Timer.PERIODIC, callback=press)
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
        print("TEST", index, widths[index-1], ticks_diff(up, down), ticks_diff(checked, down), int(seen))
        down = up = checked = None
        seen = False
    if ticks_diff(ticks_us(), last) >= 2000000:
        last = ticks_us()
        emit("sample")
    sleep_ms(5)
