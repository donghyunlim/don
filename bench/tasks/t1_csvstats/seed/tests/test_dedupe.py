import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from dedupe import dedupe


class DedupeTest(unittest.TestCase):
    def test_keeps_first_row(self):
        self.assertEqual(list(dedupe([["a", "1"], ["a", "2"], ["b", "3"]])), [["a", "1"], ["b", "3"]])


if __name__ == "__main__":
    unittest.main()
