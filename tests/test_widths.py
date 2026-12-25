import json
from pathlib import Path
import unittest


class TimingCapture(unittest.TestCase):
    def test_widths(self):
        src = Path("docs/widths.js").read_text().strip()
        data = json.loads(src.removeprefix("const captures = ").removesuffix(";"))
        targets = [10, 20, 30, 50, 100]
        self.assertEqual(len(data["timed"]), 25)
        for i, line in enumerate(data["timed"]):
            trial, target, width, check, detected = map(int, line.split()[1:])
            self.assertEqual((trial, target), (i+1, targets[i % 5]))
            self.assertLess(abs(width-target*1000), 1000)
            self.assertEqual(detected, int(width > check))
            self.assertEqual(detected, int(target >= 50))
        self.assertEqual([x[0] for x in data["button"]], targets)
        for _, line in data["button"]:
            trial, width, check, detected = map(int, line.split()[1:])
            self.assertEqual(detected, int(width > check))
