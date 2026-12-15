"""Reject partial, rounded, misassigned or contact-contaminated meter probes."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_meter_trace import compare


class MeterTrace(unittest.TestCase):
    def setUp(self):
        self.case = dict(id="p2-meter", character="parasoul", opponent="filia",
                         category="meter-path", player=2, facing_right=False, intent="move",
                         meter=[500, 99], expected_move=224, frames=[[0, 0], [0, 386], [0, 0]])
        self.rows = [dict(tick=i, move=20, p2_move=224 if i else 20, meter=500, p2_meter=value,
                          life=15500, p2_life=15500, hits=0, p2_hits=0, blocked=0, p2_blocked=0,
                          holding=0, p2_holding=0)
                     for i, value in enumerate((99, 100, 0))]

    def test_meters_and_rollback(self):
        rows = self.rows
        result = compare(self.case, rows, None, rows, rows)
        self.assertEqual(result["status"], "matched")
        self.assertEqual(result["original_meter"], [[500, 99], [500, 100], [500, 0]])
        for key in ("meter", "p2_meter"):
            changed = [dict(r) for r in rows]
            changed[1][key] -= 1
            result = compare(self.case, rows, None, changed, changed)
            self.assertEqual(result["status"], "different")
            self.assertEqual(result["first"]["tick"], 1)
            self.assertIn(key, result["first"]["differences"])
            result = compare(self.case, rows, None, rows, changed)
            self.assertEqual(result["rollback"]["tick"], 1)

    def test_fractional_meter(self):
        rows = self.rows
        rows[1]["p2_meter"] = 99.38888549804688
        rounded = [dict(r) for r in rows]
        rounded[1]["p2_meter"] = 99.3888855
        self.assertEqual(compare(self.case, rows, None, rounded, rounded)["status"], "matched")
        rounded[1]["p2_meter"] = 99.3888931274414
        self.assertEqual(compare(self.case, rows, None, rounded, rounded)["status"], "different")

    def test_missing_evidence(self):
        rows = self.rows
        result = compare(self.case, rows[:1], "interrupted", rows, rows)
        self.assertEqual(result["status"], "unsupported")
        with self.assertRaisesRegex(ValueError, "Unequal trace lengths"):
            compare(self.case, rows[:1], None, rows, rows)
        for key in ("hits", "p2_blocked", "holding", "p2_life"):
            changed = [dict(r) for r in rows]
            changed[-1][key] = 1
            with self.assertRaisesRegex(ValueError, "Contact"):
                compare(self.case, changed, None, changed, changed)
        del rows[-1]["p2_meter"]
        with self.assertRaisesRegex(ValueError, "Missing native meter"):
            compare(self.case, rows, None, rows, rows)


if __name__ == "__main__":
    unittest.main()
