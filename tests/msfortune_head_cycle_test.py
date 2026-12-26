"""Keep legal head commands and cancelled-recall controls distinct."""
import copy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import msfortune_head_cycle as suite
import msfortune_head_audit as audit


def witness(case):
    rows = [dict(tick=i, heads=1, owner_move=21, headless=1, head_move=16) for i in range(len(case["frames"]))]
    rows[6].update(owner_move=164)
    rows[case["recall_tick"]].update(owner_move=160, head_move=30)
    if case["hold"] == 150:
        rows[-1].update(headless=0, head_move=0)
    else:
        rows[case["recall_tick"]+6].update(owner_move=162)
    return rows


class HeadCycle(unittest.TestCase):
    def test_exact_input_matrix_uses_no_actor_setup(self):
        cases = list(suite.cases())
        self.assertEqual(len(cases), 32)
        self.assertEqual(len({case["id"] for case in cases}), 32)
        for delay in (182, 262):
            for hold in (2, 150):
                group = [case for case in cases if case["recall_tick"] == delay and case["hold"] == hold]
                self.assertEqual({(case["opponent"], case["player"], case["right"]) for case in group},
                                 {(enemy, side, right) for enemy in ("msfortune", "filia")
                                  for side in (1, 2) for right in (True, False)})
        for case in cases:
            self.assertNotIn("setup", case)
            actor = case["player"]-1
            keys = [pair[actor] for pair in case["frames"]]
            if not case["right"]:
                keys = list(map(suite.mirror, keys))
            self.assertEqual(keys[:7], [0]*4+[suite.D, suite.D|suite.B, suite.B|suite.LP])
            self.assertEqual(keys[case["recall_tick"]-2:case["recall_tick"]+1],
                             [suite.D, suite.D|suite.B, suite.B|suite.LP])
            self.assertFalse(any(pair[1-actor] for pair in case["frames"]))

    def test_held_recall_requires_actual_reattachment(self):
        case = next(case for case in suite.cases() if case["hold"] == 150)
        rows = witness(case)
        self.assertIsNone(suite.outcome(case, rows))
        rows[-1]["headless"] = 1
        self.assertIn("reattach", suite.outcome(case, rows))

    def test_short_recall_requires_a_cancel_and_stays_headless(self):
        case = next(case for case in suite.cases() if case["hold"] == 2)
        rows = witness(case)
        self.assertIsNone(suite.outcome(case, rows))
        rows[case["recall_tick"]+6]["owner_move"] = 21
        self.assertIn("cancel", suite.outcome(case, rows))
        rows = witness(case);rows[-1]["headless"] = 0
        self.assertIn("cancel", suite.outcome(case, rows))

    def test_missing_head_or_legal_opener_cannot_earn_credit(self):
        case = next(suite.cases());rows = witness(case)
        rows[20]["heads"] = 0
        self.assertIsNotNone(suite.outcome(case, rows))
        rows = witness(case);rows[6]["owner_move"] = 21
        self.assertIsNotNone(suite.outcome(case, rows))

    def test_head_resource_difference_survives_other_equal_fields(self):
        row = dict.fromkeys(suite.FIELDS, 0)
        actual = dict(row, checksum=123)
        self.assertIsNone(suite.difference([row], [actual]))
        actual["headless"] = 1
        self.assertEqual(suite.difference([row], [actual]),
                         dict(tick=0, differences={"headless": [0, 1]}))

    def test_full_audit_does_not_hide_later_defects_behind_birth(self):
        native = [dict.fromkeys(suite.FIELDS, 0) for _ in range(3)]
        actual = copy.deepcopy(native)
        actual[0]["head_scale"] = 1
        actual[2]["owner_move"] = 162
        self.assertEqual(audit.compare(native, actual), [
            dict(tick=0, differences={"head_scale": [0, 1]}),
            dict(tick=2, differences={"owner_move": [0, 162]})])

    def test_full_audit_preserves_an_isolated_birth_difference(self):
        native = [dict.fromkeys(suite.FIELDS, 0)]
        actual = copy.deepcopy(native);actual[0]["head_pose"] = 1030
        self.assertEqual(audit.compare(native, actual),
                         [dict(tick=0, differences={"head_pose": [0, 1030]})])


if __name__ == "__main__":
    unittest.main()
