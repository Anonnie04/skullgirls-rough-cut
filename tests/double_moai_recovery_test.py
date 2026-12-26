"""Guard Moai's legal controls, original outcome grades and fixture scope."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import double_moai_native as adapter
import double_moai_recovery as panel


def source():
    rows = []
    for stance in ("s", "j"):
        for other in ("double", "filia"):
            for player in (1, 2):
                for right in (True, False):
                    rows.append(dict(id=f"double.vs-{other}.p{player}.{stance}-gradiusmoai.super.{'r' if right else 'l'}",
                                     character="double", opponent=other, player=player, facing_right=right,
                                     category="super", gap=780, meter=[500, 500], source=21,
                                     primary_target=218 if stance == "s" else 219,
                                     expected_move=219, requires="", intent="move", frames=[[0, 0] for _ in range(318)]))
    return rows


def original():
    frames = [dict(move=21, hits=0, holding=0) for _ in range(panel.TICKS)]
    for tick in range(7, 95):
        frames[tick]["move"] = 219
    for tick in range(95, 575):
        frames[tick]["move"] = 222
    for tick in range(panel.JAB, 780):
        frames[tick]["move"] = 111
    return frames


class MoaiRecoveryTests(unittest.TestCase):
    def test_matrix_preserves_the_source_and_separates_every_tail_tick(self):
        frozen = source()
        before = deepcopy(frozen)
        cases = panel.generated(frozen)
        self.assertEqual(frozen, before)
        self.assertEqual(len(cases), 48)
        self.assertEqual({c["category"]: sum(x["category"] == c["category"] for x in cases) for c in cases},
                         {"moai-idle": 16, "moai-fire": 16, "moai-below": 16})
        for case in cases:
            self.assertEqual(len(case["frames"]), 900)
            self.assertEqual(len({id(frame) for frame in case["frames"]}), 900)
            side = case["player"]-1
            self.assertEqual(case["frames"][760][side], 16)
            self.assertEqual(case["frames"][759][side], 0)
        idle = cases[0]
        idle["frames"][899][0] = 32
        self.assertEqual(idle["frames"][898][0], 0)
        self.assertEqual(cases[2]["frames"][899][0], 0)
        with self.assertRaisesRegex(ValueError, "sixteen"):
            panel.generated(frozen[:-1])

    def test_below_meter_uses_the_identical_funded_control(self):
        cases = panel.generated(source())
        lookup = {c["id"]: c for c in cases}
        for case in cases:
            if case["category"] != "moai-below":
                continue
            funded = lookup[case["control_id"]]
            side = case["player"]-1
            self.assertEqual(case["meter"][side], 499)
            self.assertEqual(funded["meter"][side], 500)
            self.assertEqual(case["frames"], funded["frames"])
            self.assertEqual(case["intent"], "reject")
            self.assertEqual(case["control_meter"], 500)

    def test_actual_expiry_and_new_control_are_required(self):
        case = panel.generated(source())[0]
        frames = original()
        result, error = panel.observations(case, frames)
        self.assertIsNone(error)
        self.assertEqual((result["loop"], result["expiry"], result["jab"], result["recovered"]),
                         (95, 575, 760, 780))
        wrong = deepcopy(frames)
        wrong[574]["move"] = 21
        self.assertIn("480", panel.observations(case, wrong)[1])
        wrong = deepcopy(frames)
        wrong[300]["move"] = 228
        self.assertIn("natural", panel.observations(case, wrong)[1])
        wrong = deepcopy(frames)
        wrong[760]["move"] = 21
        self.assertIn("fresh", panel.observations(case, wrong)[1])
        self.assertIn("Incomplete", panel.observations(case, frames[:-1])[1])

    def test_fire_miss_and_below_meter_acceptance_do_not_gain_credit(self):
        cases = panel.generated(source())
        self.assertIn("held firing", panel.observations(cases[1], original())[1])
        self.assertIn("below", panel.observations(cases[2], original())[1])
        below = original()
        for row in below[:760]:
            row["move"] = 21
        self.assertIsNone(panel.observations(cases[2], below)[1])

    def test_native_extension_accepts_only_moai_children(self):
        case = dict(character="double")
        self.assertTrue(adapter.affects(case, [1], "tick 326, double child 74 in move 226"))
        for changed, reason in ((dict(character="filia"), "tick 326, double child 74 in move 226"),
                                (case, "tick 326, double child 49 in move 226"),
                                (case, "tick 326, double child 74 in move 21"), (case, None)):
            self.assertFalse(adapter.affects(changed, [1], reason))


if __name__ == "__main__":
    unittest.main()
