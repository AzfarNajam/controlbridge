"""Run as main.py with timed_diagram.json. Set TIMED=False for the pushbutton."""
import json
from machine import Pin, Timer
from time import ticks_us, ticks_diff, sleep_ms

TIMED = True
if TIMED:
    drive = Pin(19, Pin.OUT, value=1)
switch = Pin(18, Pin.IN, Pin.PULL_UP)
# Single producer, single consumer. Keep one slot empty to distinguish full.
size = 32
times = [0] * size
levels = bytearray(size)
head = tail = 0
overflow = False


def changed(pin):
    global head, overflow
    following = (head + 1) % size
    if following == tail:
        overflow = True
        return
    times[head] = ticks_us()
    levels[head] = pin.value()
    head = following


def emit(kind, level, stamp):
    print(json.dumps({"device": "esp32-lab", "kind": kind,
                      "lid_open": level == 0, "us": stamp}))


switch.irq(handler=changed, trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING)
if TIMED:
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

confirmed = switch.value()
last = ticks_us()
down = up = check = None
seen = False
emit("sample", confirmed, last)
while True:
    if overflow:
        raise RuntimeError("Event queue overflow. Evidence incomplete.")
    if tail != head:
        # Drain only the edges present at the start of this batch.
        boundary = head
        while tail != boundary:
            stamp, level = times[tail], levels[tail]
            tail = (tail + 1) % size
            if not TIMED:
                emit("raw", level, stamp)
            elif level == 0:
                down = stamp
            else:
                up = stamp
        sleep_ms(30)
        current = switch.value()
        now = ticks_us()
        if TIMED and down is not None and check is None:
            check = now
        if current != confirmed:
            confirmed = current
            if TIMED:
                seen = seen or current == 0
            else:
                emit("confirmed", confirmed, now)
    if TIMED and up is not None and down is not None and confirmed == 1 and not overflow:
        print("PAIR", index, widths[index-1], down, up, check, int(seen))
        down = up = check = None
        seen = False
    if ticks_diff(ticks_us(), last) >= 2000000:
        last = ticks_us()
        emit("sample", confirmed, last)
    sleep_ms(5)
