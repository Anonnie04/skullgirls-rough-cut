"""Check that held-command markers and rollback results stay distinct."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_intro_choices import result


class IntroCommandTest(unittest.TestCase):
    def setUp(self):
        self.key = "squigly.p1.hp.r"
        self.frame = [625, 1, 0, 1, 1500, 0, 1, 1, 51, 0, 1]
        self.case = dict(command=624, markers=[[7, 624, 0], [7, 625, 1]], rows=[self.frame], reason=None)

    def test_immediate_link_counts_as_seen(self):
        row = result(self.key, self.case, [self.frame], [self.frame])
        self.assertTrue(row["original_command_seen"])
        self.assertEqual(row["status"], "matched")
        self.case["markers"].pop(0)
        row = result(self.key, self.case, [self.frame], [self.frame])
        self.assertFalse(row["original_command_seen"])
        self.assertEqual(row["status"], "matched")

    def test_restore_and_first_cue_difference(self):
        other = self.frame.copy()
        other[-1] = 2
        replay = result(self.key, self.case, [self.frame], [other])
        self.assertTrue(replay["rollback"])
        self.assertEqual(replay["status"], "different")
        wrong = result(self.key, self.case, [other], [other])
        self.assertEqual(wrong["first"], {"tick": 0, "diff": {"signal": [1, 2]}})


if __name__ == "__main__":
    unittest.main()

