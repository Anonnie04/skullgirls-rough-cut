"""Check the rider prefix and target handoff guards without the installed game."""

from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_intro_rider import ENTRY, validate


class RiderTest(unittest.TestCase):
    def setUp(self):
        body = [596, 4, 371, 2, 1500, 0, 1, 1, 1, 0, 2, 0, 0, 0]
        rider = [4, 1, 4, 214, 1232.5, 369, 1, 1, 1, 1, 0, 0, 0, 17.121952]
        self.old = dict(entry=ENTRY, reason=None, rows=[
            {"body": body.copy(), "1.1": rider.copy()} for _ in range(683)
        ])
        self.new = dict(reason=None, rows=deepcopy(self.old["rows"][:380]))
        rows = self.new["rows"]
        rows[128]["1.1"][12] = 6.36904764
        rows[197]["body"][1] = 6
        rows[-1]["body"][10] = 0
        self.events = [[128, "read", "JumpRise_Setup"], [196, "write", "JumpLand_Recovery_F"]]

    def test_accept_two_lengths_and_reject_early_completion(self):
        validate(self.old, self.new, self.events, 0)
        with self.assertRaisesRegex(ValueError, "Incomplete release"):
            validate(self.old, self.new, self.events, 1)
        del self.new["rows"][-3:-1]
        validate(self.old, self.new, self.events, 1)

    def test_reject_changed_prop_before_linked_read(self):
        self.new["rows"][127]["1.1"][4] += 0.01
        with self.assertRaisesRegex(ValueError, "prefix"):
            validate(self.old, self.new, self.events, 0)

    def test_require_actual_script_and_owner_signal(self):
        with self.assertRaisesRegex(ValueError, "script order"):
            validate(self.old, self.new, self.events[:-1], 0)
        self.new["rows"][197]["body"][1] = 4
        with self.assertRaisesRegex(ValueError, "handoff"):
            validate(self.old, self.new, self.events, 0)


if __name__ == "__main__":
    unittest.main()

