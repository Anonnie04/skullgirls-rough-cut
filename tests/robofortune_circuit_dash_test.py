"""Keep live Circuit Breaker evidence distinct from seeded flags and misses."""
from copy import deepcopy
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import robofortune_circuit_dash as suite


def reference(case):
    tick = case["command_tick"]
    rows = []
    for frame in range(len(case["frames"])):
        active = case["circuit_active"] and frame >= 151
        rows.append(dict(tick=frame, move=21, dashes=0 if active and frame >= tick else 1,
                         flag29=active, timer=[dict(child=57, move=0, remaining=900-max(0, frame-151))] if active else []))
    return dict(frames=[dict(tick=i) for i in range(len(rows))], witness=rows,
                selections=[[6, 21, 195], [tick, case["source"], case["primary_target"]],
                            [tick, case["primary_target"], case["expected_move"]]] if case["circuit_active"] else [],
                terminals=[dict(tick=tick+30, child=0, move=4)] if case["circuit_active"] else [], reason=None)


class CircuitDashTests(unittest.TestCase):
    def test_exact_assignment_and_branch_matrix(self):
        cases = list(suite.cases())
        self.assertEqual(len(cases), 128)
        self.assertEqual(len({c["id"] for c in cases}), 128)
        self.assertEqual(sum(c["circuit_active"] for c in cases), 96)
        for active, phase in ((True, "takeoff"), (True, "rise"), (True, "fall"), (False, "fall")):
            for back in ("forward", "back"):
                for command in ("tap", "pp"):
                    label = f"circuit-{'on' if active else 'off'}-{phase}-{back}-{command}"
                    batch = [c for c in cases if c["id"].split(".")[3] == label]
                    self.assertEqual(len(batch), 8)
                    self.assertEqual({(c["opponent"], c["player"], c["facing_right"]) for c in batch},
                                     {(o, p, r) for o in ("robofortune", "filia") for p in (1, 2) for r in (True, False)})
                    for c in batch:
                        actor = c["player"]-1
                        keys = [row[actor] for row in c["frames"]]
                        if c["facing_right"] != (c["player"] == 1):
                            keys = [suite.mirror(key) for key in keys]
                        self.assertEqual(keys[4:7], [suite.D, suite.D|suite.B, suite.B|suite.LP|suite.MP] if active else [0]*3)
                        self.assertTrue(all(row[1-actor] == 0 for row in c["frames"]))

    def test_live_timer_and_exact_input_branch_are_required(self):
        case = next(suite.cases())
        original = reference(case)
        self.assertIsNone(suite.outcome(case, original))
        for mutation in ("early_flag", "no_timer", "expired", "missing_input", "unspent", "missing_terminal", "short"):
            changed = deepcopy(original)
            if mutation == "early_flag": changed["witness"][0]["flag29"] = True
            if mutation == "no_timer": changed["witness"][151]["timer"] = []
            if mutation == "expired": changed["witness"][case["command_tick"]-1]["timer"][0]["remaining"] = 0
            if mutation == "missing_input": changed["selections"] = []
            if mutation == "unspent": changed["witness"][case["command_tick"]]["dashes"] = 1
            if mutation == "missing_terminal": changed["terminals"] = []
            if mutation == "short": changed["frames"].pop()
            self.assertIsNotNone(suite.outcome(case, changed), mutation)

    def test_inactive_controls_cannot_claim_an_air_dash(self):
        case = next(c for c in suite.cases() if not c["circuit_active"])
        original = reference(case)
        self.assertIsNone(suite.outcome(case, original))
        original["selections"] = [[case["command_tick"], case["source"], case["primary_target"]]]
        self.assertIsNotNone(suite.outcome(case, original))
        original = reference(case)
        original["witness"][200]["flag29"] = True
        self.assertIsNotNone(suite.outcome(case, original))
        original = reference(case)
        original["selections"] = [[341, 129, 104]]
        self.assertIsNone(suite.outcome(case, original))

    def test_buffered_request_spends_on_the_visible_dash_record(self):
        case = next(suite.cases())
        original = reference(case)
        tick = case["command_tick"]
        visible = tick+8
        original["selections"][-1][0] = visible
        for row in original["witness"][tick:visible]:
            row["dashes"] = 1
        self.assertIsNone(suite.outcome(case, original))
        original["witness"][visible]["dashes"] = 1
        self.assertIsNotNone(suite.outcome(case, original))


if __name__ == "__main__":
    unittest.main()
