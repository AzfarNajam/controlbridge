# ControlBridge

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

This simulation did not test physical hardware, contact bounce rejection or burst capacity. Device events are separate from storage assessments.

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
