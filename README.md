# ControlBridge

[![Verification](https://github.com/AzfarNajam/controlbridge/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/AzfarNajam/controlbridge/actions/workflows/ci.yml)

ControlBridge is an offline security controls lab. It evaluates whether synthetic evidence explicitly shows that a storage account disallows anonymous blob access. The report keeps evidence quality visible so that missing or stale data cannot quietly become a pass.

```mermaid
flowchart LR
    A[Synthetic evidence JSON] --> B[Validate schema and timestamps]
    B --> C[Check collection success and 24-hour freshness]
    C --> D[Assess account-level setting]
    D --> E[Pass, fail or unknown]
    A --> F[Original evidence]
    E --> G[Assessment JSON and searchable HTML]
    F --> H[SHA-256 manifest]
    G --> H
```

## ESP32 timing lab

Imagine a technician opening a locked equipment cabinet once. A mechanical switch can make and break contact several times as it settles. A monitor that sends an alert on every callback can flood the operator with duplicate alarms. A monitor that checks only after a delay can lose evidence of brief activity.

ControlBridge queues the timestamp and input level observed by each callback. After draining a batch, it waits 30 ms, reads the pin again and reports a confirmed change only if the sampled state differs from the last confirmed state. This keeps short activity available for review while giving operators a quieter event stream. A single delayed sample cannot establish that the contact stayed stable for the whole interval.

| Who might use this | Problem | How the two records help |
| --- | --- | --- |
| Security operators monitoring kiosks or payment terminals | One service visit can produce repeated enclosure alerts | Count confirmed openings and compare their times with authorised maintenance |
| Field engineers maintaining meter cabinets | An intermittent switch can look like repeated access | Inspect callback clusters alongside confirmed changes before dispatching a technician |
| Firmware developers testing door sensors | A brief pulse can disappear between samples | Replay short pulses and bursts, check ordering and flag incomplete logs when the queue fills |

A switch alone cannot identify who opened a cabinet or establish tampering. These are potential applications. The lab has no persistent event storage or deployed alarm integration.

### Contact bounce experiment

Five Wokwi presses with bounce enabled produced **109 callbacks and five confirmed open/close cycles**. With bounce disabled the same five actions produced **10 callbacks and five confirmed cycles**. Each cycle ended closed. No extra confirmed openings appeared in either series.

| Input | Raw callbacks per cycle | Confirmed levels per cycle |
| --- | --- | --- |
| Python replay, clean | 2 | 0 → 1 |
| Python replay, scripted bounce | 6 | 0 → 1 |
| Wokwi, bounce disabled | 2, 2, 2, 2, 2 | 0 → 1 in all five |
| Wokwi, bounce enabled | 20, 23, 21, 21, 24 | 0 → 1 in all five |

The [automated comparison](tests/test_recorder.py) checks the [saved Wokwi summaries](docs/bounce.json) against the recorder's Python replay. Python supplies three ideal transitions on press and three on release. Wokwi callbacks sometimes read the same level repeatedly. Callback counts therefore describe software observations and cannot establish the number of electrical transitions. The agreement concerns confirmed states. CI reads saved results and does not launch Wokwi.

To reproduce the experiment, open a Wokwi MicroPython ESP32 project. Use [the button diagram](controlbridge/esp32/diagram.json) and [the measurement probe](controlbridge/esp32/bounce_probe.py) as main.py. Set the ESP32 env attribute to `micropython-20260406-v1.28.0` and the button's `bounce` attribute to `"1"`. Press and release five times, requesting roughly 350 ms per hold. Wait for a serial line after each release. Restart with `"0"` and repeat. Actual hold times were not measured.

The probe uses the recorder's manual queue and delayed check with compact logging. After over 120 ms of quiet following release it prints the callback count, sampled levels and confirmed levels. Zero means open. The 120 ms interval groups trials only. The saved summaries retain counts and confirmations. Exact counts can vary with scheduling. These ten simulated cycles cannot establish hardware reliability or behaviour under sustained bursts.

### Clean pulse experiment

[Open the dashboard source](docs/index.html) or open `docs/index.html` in a browser after downloading the repository. No server or hardware is required. Select a pulse width and trial to inspect both Wokwi serial records. The live controls run an independent browser model.

| Pulse | Before, opening reported | After, edge pair recorded | After, open at delayed check |
| --- | --- | --- | --- |
| 10 ms | 0/5 | 5/5 | 0/5 |
| 20 ms | 0/5 | 5/5 | 0/5 |
| 30 ms | 0/5 | 5/5 | 0/5 |
| 50 ms | 5/5 | 5/5 | 5/5 |
| 100 ms | 5/5 | 5/5 | 5/5 |

The previous monitor reported 10 openings. The new recorder saved all 25 pairs of transitions. Only 10 signals were still active at the delayed check. Capturing a short pulse provides evidence for investigation. It cannot establish the cause or prove a physical lid opened.

### Reproduce the comparison

1. Start a MicroPython ESP32 project in Wokwi. Use [the timed circuit](controlbridge/esp32/timed_diagram.json) as diagram.json. GPIO 19 supplies clean active-low pulses to GPIO 18 every 257 ms.
2. Run [timed_probe.py](controlbridge/esp32/timed_probe.py) as main.py, then repeat with [recorder.py](controlbridge/esp32/recorder.py). Leave TIMED enabled. Each run cycles through five widths five times.
3. Compare TEST and PAIR lines with [the baseline](docs/widths.js) and [the new captures](docs/pairs.js). PAIR contains trial ID, target in milliseconds, falling edge, rising edge and first check in microseconds, then the open flag. Subtract the falling timestamp from the rising timestamp for observed width. Scheduling can change results near 30 ms.
4. For manual practice use [the button circuit](controlbridge/esp32/diagram.json) with TIMED disabled. Inspect raw transitions separately from confirmed state changes. The interrupt stores timestamp and level in a bounded queue. The main loop processes events and checks the level after a 30 ms wait. The queue holds 31 pending entries and stops the run on overflow. The queue is volatile. Save the serial log to retain evidence.

## What the tests verify

The [timing tests](tests/test_widths.py) and [paired capture tests](tests/test_pairs.py) check the saved Wokwi serial records above. The [recorder tests](tests/test_recorder.py) run the manual-mode firmware on Python with a simulated clock and GPIO input. Run just those tests with `python -m unittest discover -s tests -p test_recorder.py -v`.

| Simulated input | Expected recorder behaviour |
| --- | --- |
| 10 ms pulse ending during the wait | Keep both edges without confirming an opening |
| Three transitions on press and three on release | Keep all six edges and confirm one opening and one closing |
| 31 edges before the first poll | Retain all 31 in order |
| 32 edges before the first poll | Stop and flag incomplete evidence |
| Three batches of 20 edges | Preserve all 60 timestamps and levels as the queue wraps |

The timed Wokwi runs used clean pulses. The separate button experiment used simulated bounce. Physical contact bounce, interrupt latency and maximum hardware event rates remain unmeasured.

The [storage tests](tests/test_pipeline.py) cover evidence freshness, invalid inputs, report integrity, HTML escaping and exit status. Storage decisions are independent of device events.

## Run the example

Use Python 3.11 or newer. The source checkout runs with the standard library. From the repository root:

```sh
python -m unittest discover -s tests -v
python -m controlbridge --as-of 2026-11-16T12:00:00Z --output outputs/example
```

Use a fresh output directory for each run. Open `outputs/example/report.html` in a browser. Filter by result and select a case to see its reason and original evidence. Add `--gate` to return exit code 1 when a case is fail or unknown. The demo returns **one pass, one fail and three unknowns**.

| Observed condition | Decision |
| --- | --- |
| Fresh, successful collection with explicit false | Pass |
| Fresh, successful collection with explicit true | Fail |
| Missing setting, stale evidence or collection failure | Unknown |

A false setting shows the account disallows anonymous blob access. A true setting permits that access to be configured. Actual exposure depends on container settings. The manifest provides integrity checks for the generated files. Verifying origin would require an independent trust mechanism. This lab runs on fixtures and evaluates one local rule.

[Generated assessment](demo/assessment.json) · [HTML report](demo/report.html) · [Integrity manifest](demo/manifest.json)
