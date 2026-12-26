"""Keep a visible successor separate from the native input link that selected it."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import cerebella_transition_audit as audit


class CerebellaTransitionAuditTests(unittest.TestCase):
    def test_each_branch_covers_both_slots_facings_and_eligible_opponents(self):
        cases = list(audit.generate())
        audit.runner.validate(cases)
        groups = {}
        for case in cases:
            groups.setdefault(case["id"].split(".")[3], []).append(case)
        self.assertEqual(len(groups), 19)
        self.assertEqual(len(cases), 152)
        expected = {(o, p, r) for o in ("cerebella", "filia") for p in (1, 2) for r in (True, False)}
        for family in groups.values():
            self.assertEqual({(c["opponent"], c["player"], c["facing_right"]) for c in family}, expected)
            self.assertEqual(len(family), len(expected))
            relative = []
            for case in family:
                frames = case["frames"]
                if not case["facing_right"] == (case["player"] == 1):
                    frames = [[audit.mirror(a), audit.mirror(b)] for a, b in frames]
                relative.append(frames if case["player"] == 1 else [[b, a] for a, b in frames])
            self.assertTrue(all(frames == relative[0] for frames in relative))

    def test_source_and_destination_are_both_required(self):
        case = dict(id="run", source=197, primary_target=201, frames=[0])
        with patch.object(audit.runner, "compare", side_effect=lambda *args: dict(status="matched")):
            for events in ([], [[0, 198, 201]], [[0, 197, 203]]):
                row = audit.result(case, [], [], [dict(move=203)], events)
                self.assertEqual(row["status"], "unreached")
                self.assertFalse(row["target_selected"])
            row = audit.result(case, [], [], [dict(move=203)], [[0, 197, 201], [0, 201, 203]])
            self.assertEqual(row["status"], "matched")
            self.assertTrue(row["target_selected"])

    def test_action_miss_cannot_hide_frame_difference(self):
        case = dict(id="run", source=197, primary_target=201, frames=[0])
        with patch.object(audit.runner, "compare", return_value=dict(status="different", first=dict(tick=0))):
            row = audit.result(case, [], [], [dict(move=203)], [])
            self.assertEqual(row["status"], "different")
            self.assertEqual(row["first"], dict(tick=0))
        with self.assertRaisesRegex(ValueError, "Incomplete original"):
            audit.result(case, [], [], [], [])


if __name__ == "__main__":
    unittest.main()
