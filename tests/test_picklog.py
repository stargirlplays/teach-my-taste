import tempfile
import unittest
from pathlib import Path

from tastekit import picklog


class PickLogTests(unittest.TestCase):
    def test_append_and_read(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "PICK-LOG.md"
            n1 = picklog.append_row(p, "b", "a", "too | harsh", "Soft light", "Open", today="2026-12-05")
            n2 = picklog.append_row(p, "", "", "note", "Rule two", "Promoted", today="2026-12-05")
            self.assertEqual((n1, n2), (1, 2))
            rows = picklog.read_rows(p)
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["wrong"], "too / harsh")
            self.assertEqual(rows[1]["status"], "Promoted")

    def test_repeat_detection(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "PICK-LOG.md"
            picklog.append_row(p, "", "", "Hard black shadows too harsh for calm set", "Soft overcast light, almost no shadow", "Open")
            rows = picklog.read_rows(p)
            self.assertEqual(picklog.times_seen(rows, ["Soft overcast light with almost no shadow"]), 1)
            self.assertEqual(picklog.times_seen(rows, ["Props are handmade ceramic"]), 0)

    def test_missing_log_is_empty(self):
        self.assertEqual(picklog.read_rows(Path("/nonexistent/PICK-LOG.md")), [])


if __name__ == "__main__":
    unittest.main()
