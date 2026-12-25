import json
from pathlib import Path
import unittest


class EdgeCapture(unittest.TestCase):
    def test_matched_recordings(self):
        def read(name, declaration):
            src = Path('docs', name).read_text(encoding='utf-8').strip()
            return json.loads(src.removeprefix(declaration).removesuffix(';'))

        before = read('widths.js', 'const captures = ')['timed']
        after = read('pairs.js', 'const recordedPairs = ')
        self.assertEqual(len(after), 25)
        confirmed = 0
        previous = 0
        for i, (old, new) in enumerate(zip(before, after, strict=True), 1):
            tag, trial, target, down, up, check, flag = new.split()
            self.assertEqual(tag, 'PAIR')
            self.assertEqual([trial, target], old.split()[1:3])
            self.assertEqual(int(trial), i)
            down, up, check = map(int, (down, up, check))
            self.assertLess(previous, down)
            self.assertLess(down, up)
            self.assertLess(abs(up-down-int(target)*1000), 1000)
            self.assertGreaterEqual(check-down, 30000)
            self.assertEqual(int(flag), int(check < up))
            confirmed += int(flag)
            previous = max(check, up)
        self.assertEqual(confirmed, 10)
