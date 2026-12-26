"""Replay active-low button edges through the recorder's manual mode on CPython."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch


RECORDER = Path(__file__).resolve().parents[1] / "controlbridge/esp32/recorder.py"


class ReplayComplete(Exception):
    """Stop the firmware's infinite polling loop after the last scheduled edge."""


class Button:
    IN, PULL_UP, IRQ_FALLING, IRQ_RISING = 1, 2, 4, 8

    def __init__(self, number, mode, pull):
        self.level = 1

    def value(self):
        return self.level

    def irq(self, handler, trigger):
        self.handler = handler


def replay(edges):
    """Toggle the input at each given microsecond, including during sleep_ms."""
    events = []
    now = 0
    pending = iter(edges)
    next_edge = next(pending, None)

    def sleep_ms(ms):
        nonlocal now, next_edge
        end = now + ms * 1000
        while next_edge is not None and next_edge <= end:
            now = next_edge
            button = namespace["switch"]
            button.level ^= 1
            button.handler(button)
            next_edge = next(pending, None)
        now = end
        if now > edges[-1] + 150_000:
            raise ReplayComplete

    machine = SimpleNamespace(Pin=Button, Timer=None)
    clock = SimpleNamespace(ticks_us=lambda: now, ticks_diff=lambda a, b: a-b,
                            sleep_ms=sleep_ms)
    namespace = {"print": lambda line: events.append(json.loads(line))}
    source = RECORDER.read_text(encoding="utf-8")
    if source.count("TIMED = True") != 1:
        raise AssertionError("Check the recorder's manual-mode switch")
    source = source.replace("TIMED = True", "TIMED = False")
    with patch.dict(sys.modules, machine=machine, time=clock):
        try:
            exec(compile(source, str(RECORDER), "exec"), namespace)
        except ReplayComplete:
            pass
    return events


class RecorderTests(unittest.TestCase):
    def check_replay(self, edges, expected_states):
        events = replay(edges)
        raw = [(e["us"], e["lid_open"]) for e in events if e["kind"] == "raw"]
        self.assertEqual(raw, [(t, i % 2 == 0) for i, t in enumerate(edges)])
        confirmed = [e["lid_open"] for e in events if e["kind"] == "confirmed"]
        self.assertEqual(confirmed, expected_states)

    def test_short_pulse_during_wait_keeps_both_edges(self):
        self.check_replay([1000, 11000], [])

    def test_bouncing_press_and_release_confirm_once_each(self):
        self.check_replay([1000, 3000, 7000, 101000, 103000, 107000], [True, False])

    def test_wokwi_confirmations_match_host_replay(self):
        capture = RECORDER.parents[2] / "docs" / "bounce.json"
        data = json.loads(capture.read_text(encoding="utf-8"))
        for mode, edges in (("bounce_off", [1000, 101000]),
                            ("bounce_on", [1000, 3000, 7000, 101000, 103000, 107000])):
            states = "".join("0" if e["lid_open"] else "1" for e in replay(edges)
                             if e["kind"] == "confirmed")
            self.assertEqual(states, "01")
            self.assertEqual(len(data[mode]), 5)
            for trial, (callbacks, recorded) in enumerate(data[mode], 1):
                with self.subTest(mode=mode, trial=trial):
                    self.assertEqual(recorded, states)
                    if mode == "bounce_off":
                        self.assertEqual(callbacks, 2)
                    else:
                        self.assertGreater(callbacks, 2)

    def test_31_pending_edges_are_retained(self):
        self.check_replay(list(range(100, 3200, 100)), [True])

    def test_32nd_pending_edge_signals_incomplete_evidence(self):
        with self.assertRaisesRegex(RuntimeError, "overflow.*incomplete"):
            replay(list(range(100, 3300, 100)))

    def test_queue_wrap_preserves_order_across_batches(self):
        edges = [base + offset for base in (0, 100000, 200000)
                 for offset in range(100, 2100, 100)]
        self.check_replay(edges, [])
