"""Require a live earned knockdown, real second contact and complete recovery."""

from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import peacock_live_otg as suite
from roster_live_contacts import trace


class LiveOtgTest(unittest.TestCase):
    def setUp(self):
        self.case = next(c for c in suite.generate() if c["otg_family"] == "bang-floor")
        self.frames = [dict(move=20, p2_move=20, hits=2, p2_life=14050)]
        self.contacts = [dict(tick=21, source_move=133, blocked=False, capture=False, child=None,
                              before=dict(name="Stand", y=0), after=dict(name="Hit_Tripped")),
                         dict(tick=80, source_move=1, blocked=False, capture=False, child=22,
                              before=dict(name="OnFloor_Front_LieThere_ForReal", y=0,
                                          categories=[suite.OriginalCamera.hash("Knockdown"),
                                                      suite.OriginalCamera.hash("DownFront")]),
                              after=dict(name="OTG_Hit_Front_Start"))]

    def test_panel_starts_neutral_and_has_complete_slot_direction_matrix(self):
        cases = list(suite.generate())
        self.assertEqual(len(cases), 40)
        for family in {c["otg_family"] for c in cases}:
            self.assertEqual({(c["opponent"], c["player"], c["facing_right"]) for c in cases
                              if c["otg_family"] == family},
                             {(other, player, right) for other in ("peacock", "filia")
                              for player in (1, 2) for right in (True, False)})
        for case in cases:
            self.assertEqual(len(case["frames"]), 300)
            self.assertEqual(case["frames"][:4], [[0, 0]] * 4)
            self.assertFalse({"setup", "source_move", "recovery_source"}.intersection(case))

    def test_grounded_otg_is_positive_only_after_the_earned_sweep(self):
        result = suite.outcomes(self.case, self.frames, self.contacts)
        self.assertTrue(result["otg"])
        self.assertTrue(result["ground_otg"])
        self.contacts[1]["before"]["name"] = "Stand"
        with self.assertRaisesRegex(ValueError, "live knockdown"):
            suite.outcomes(self.case, self.frames, self.contacts)

    def test_second_ordinary_hit_does_not_prove_otg(self):
        self.contacts[1]["after"]["name"] = "s.HitMid1"
        with self.assertRaisesRegex(ValueError, "OTG control"):
            suite.outcomes(self.case, self.frames, self.contacts)

    def test_down_front_and_knockdown_categories_are_required(self):
        self.contacts[1]["before"]["categories"].pop()
        with self.assertRaisesRegex(ValueError, "live knockdown"):
            suite.outcomes(self.case, self.frames, self.contacts)

    def test_equal_missed_followup_has_no_otg_credit(self):
        case = dict(self.case, opponent="filia")
        frames = [dict(move=20, p2_move=20, hits=1, p2_life=14400)]
        result = suite.outcomes(case, frames, self.contacts[:1])
        self.assertTrue(result["intentional_missed_followup"])
        self.assertFalse(result["otg"])
        self.assertFalse(result["ground_otg"])

    def test_incomplete_recovery_cannot_pass(self):
        self.frames[-1]["p2_move"] = 265
        with self.assertRaisesRegex(ValueError, "finish recovery"):
            suite.outcomes(self.case, self.frames, self.contacts)

    def test_reference_failure_restores_the_observer(self):
        contact = lambda *_: None
        scene = SimpleNamespace(native_contact=contact)

        def failed(_):
            yield {"tick": 0}
            raise RuntimeError("Original execution stopped")

        oracle = SimpleNamespace(collision=scene, run_case=failed)
        with self.assertRaisesRegex(RuntimeError, "Original execution stopped"):
            trace(oracle, dict(id="test", frames=[[0, 0]] * 2))
        self.assertIs(scene.native_contact, contact)


if __name__ == "__main__":
    unittest.main()
