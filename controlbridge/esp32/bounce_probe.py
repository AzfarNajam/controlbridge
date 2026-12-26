"""Wokwi manual recorder with per-cycle logging. Use the GPIO 18 button diagram."""
import json
from machine import Pin, Timer
from time import ticks_us, ticks_diff, sleep_ms
TIMED = False
switch = Pin(18, Pin.IN, Pin.PULL_UP)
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

raw = []
states = []
def emit(kind, level, stamp):
    if kind == 'raw':
        raw.append((stamp,level))
    if kind == 'confirmed':
        states.append((stamp,level))

switch.irq(handler=changed, trigger=Pin.IRQ_FALLING | Pin.IRQ_RISING)
confirmed = switch.value()
last = ticks_us()
down = up = check = None
seen = False
emit("sample", confirmed, last)
while True:
    if overflow:
        raise RuntimeError("Event queue overflow. Evidence incomplete.")
    if tail != head:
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
    if ticks_diff(ticks_us(), last) >= 2000000:
        last = ticks_us()
        emit("sample", confirmed, last)
    sleep_ms(5)
    if raw and tail == head and ticks_diff(ticks_us(),raw[-1][0]) > 120000 and switch.value() == 1:
        print(len(raw), ''.join(str(v) for s,v in raw), ''.join(str(v) for s,v in states))
        raw.clear()
        states.clear()
