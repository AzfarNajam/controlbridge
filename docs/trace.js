const trace = {
  "poll": {
    "ms": 523,
    "lines": [
      "{\"lid_open\": false, \"device\": \"esp32-lab\"}",
      "{\"lid_open\": false, \"device\": \"esp32-lab\"}",
      "{\"lid_open\": false, \"device\": \"esp32-lab\"}"
    ],
    "decisions": [
      "pass",
      "pass",
      "pass"
    ]
  },
  "irq": {
    "ms": 532,
    "lines": [
      "{\"kind\": \"sample\", \"device\": \"esp32-lab\", \"lid_open\": false}",
      "{\"kind\": \"edge\", \"device\": \"esp32-lab\", \"lid_open\": true}",
      "{\"kind\": \"edge\", \"device\": \"esp32-lab\", \"lid_open\": false}",
      "{\"kind\": \"sample\", \"device\": \"esp32-lab\", \"lid_open\": false}",
      "{\"kind\": \"sample\", \"device\": \"esp32-lab\", \"lid_open\": false}"
    ],
    "decisions": [
      "pass",
      "fail",
      "pass",
      "pass",
      "pass"
    ]
  }
};
