"""Check the mirror entrance comparison and stop handling without game files."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_intros import compare, native, trial


class IntroComparison(unittest.TestCase):
    def setUp(self):
        self.key = "peacock.3.0.1"
        body = [547, 1, 197, 154, 1500, 0, 1, 0, 1, 1, 2, 0, 0, 0]
        prop = [0, 1, 3, 1860, 1354, 0, 1, 1, 1, 1, 0, 0, 0, 0]
        self.assertEqual(len(body), len(native.FIELDS))
        self.cases = {
            self.key: dict(rows=[{"body": body, "66.0": prop}] * 3, entry="Intro_Car_ForReal",
                           count=4, reason=None),
            "peacock.0.1.0": dict(rows=[{"body": body}] * 2, count=4, reason=None),
        }
        self.host = [{"body": body.copy(), "66.4": [*prop, 3]} for _ in range(2)] + [None]

    def check(self, restored=None):
        return compare(self.cases, self.key, self.host, self.host if restored is None else restored)

    def test_partner_cycle_and_only_final_end_allowed(self):
        self.assertEqual(trial("peacock.0.1.0", self.cases["peacock.0.1.0"], False),
                         "peacock.0.1.0 1 0 3 2 -1")
        self.assertEqual(self.check()["status"], "matched")
        self.host.pop(1)
        self.assertEqual(self.check()["first"], {"tick": 1, "diff": {"scene": ["live", "end"]}})

    def test_no_fuzzy_position_or_reassigned_prop(self):
        self.host[0]["66.4"][4] = 1354.54565
        self.host[1]["66.5"] = self.host[1].pop("66.4")
        result = self.check()
        self.assertEqual(result["status"], "different")
        self.assertEqual(result["first"]["tick"], 0)
        self.assertEqual(result["fields"], {"66.0.x": 1, "66.0.serial": 1})

    def test_stopped_prefix_and_restore_are_separate(self):
        self.cases[self.key]["reason"] = "unmeasured marker"
        self.cases[self.key]["rows"].pop()
        self.host.pop()
        self.assertEqual(self.check()["status"], "unsupported")
        restored = deepcopy(self.host)
        restored[1]["66.4"][-1] += 1
        result = self.check(restored)
        self.assertTrue(result["rollback"])
        self.assertEqual(result["status"], "different")
        self.assertIsNone(result["first"])


if __name__ == "__main__":
    unittest.main()

