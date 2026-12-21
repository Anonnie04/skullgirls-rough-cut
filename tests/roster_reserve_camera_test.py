"""Inspect the actual lead input and check full reserve camera report coverage."""

from collections import Counter
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_inventory import B, F
from filia_original import options
from roster_fast import FastRosterReference
from roster_inventory import CHARACTERS
import roster_reserve_camera as camera
from roster_reserve_tools import runner


class CameraChecks(unittest.TestCase):
    args, _ = options([])
    previous = reports = None

    def test_lead_and_camera(self):
        a = self.args
        oracle = FastRosterReference(a.exe, a.dump, a.data, a.modules)
        oracle.native.set_floor(64)
        for side in (1, 2):
            for right in (True, False):
                with self.subTest(player=side, right=right):
                    self.probe(oracle, side, right)

    def probe(self, oracle, side, right):
        create = camera.recovery._actors
        masks, pairings = [], []

        def inspect(*args):
            reserve, source, point, victim = create(*args)
            pair = reserve.viewport.pair
            advance = point.advance

            def viewport(first, second, snap):
                pairings.append((first is point, second is victim, first is victim, second is point))
                return pair(first, second, snap)

            def lead(mask):
                masks.append((mask, reserve.right, point.x))
                return advance(mask)

            reserve.viewport.pair = viewport
            point.advance = lead
            return reserve, source, point, victim

        case = dict(character="squigly", player=side, right=right, opponent="squigly",
                    probe="throw", intent="grab", ordinal=2, target=140, behind=725,
                    gap=95, defense=-1)
        result = dict(frames=[])
        with patch.object(camera.recovery, "_actors", inspect):
            camera.measure(oracle, case, result)
        self.assertNotIn("unreached", result)
        expected_pair = (True, True, False, False) if side == 1 else (False, False, True, True)
        self.assertEqual(set(pairings), {expected_pair})
        self.assertEqual([x[0] for x in masks[:79]], [0]*60 + [B if right else F]*18 + [0])
        self.assertNotEqual(masks[60][1], right)
        self.assertLess((1 if right else -1)*(masks[61][2] - masks[60][2]), 0)
        self.assertEqual(result["write"]["after"], 12)
        self.assertEqual(len(result["frames"]), 81)
        if side == 1 and right:
            self.assertEqual(result["frames"][61]["p2_x"], 954)
            self.assertEqual(result["frames"][64]["p2_x"], 858)

    def test_no_lost_match(self):
        if self.previous is None or self.reports is None:
            self.skipTest("Provide --previous and --reports for full camera comparison")

        def load(folder, name):
            report = json.loads((folder / (name + ".json")).read_bytes())
            cases = list(map(json.loads, (folder / (name + ".jsonl")).read_bytes().splitlines()))
            self.assertEqual([r["id"] for r in report["results"]], [c["id"] for c in cases])
            self.assertEqual(len({c["id"] for c in cases}), len(cases))
            self.assertEqual(report["reference_key"], runner.key(cases))
            self.assertTrue(report["order_checked"] and report["restore_checked"])
            raw = json.loads((folder / report["reference_file"]).read_bytes())
            self.assertEqual(set(raw), {c["id"] for c in cases})
            return {c["id"]: (c, r, raw[c["id"]]) for c, r in zip(cases, report["results"], strict=True)
                    if c["probe"] == "throw"}

        statuses = Counter()
        for name in CHARACTERS:
            prior = load(self.previous, name)
            latest = load(self.reports, name)
            self.assertEqual(set(prior), set(latest))
            self.assertEqual(len(latest), 48)
            coverage = Counter((c["player"], c["right"], c["opponent"], c["intent"])
                               for c, _, _ in latest.values())
            self.assertEqual(coverage, Counter({(p, right, actor, outcome): 2
                             for p in (1, 2) for right in (True, False) for actor in (name, "filia")
                             for outcome in ("grab", "tech-last", "tech-late")}))
            for key, (c, row, raw) in latest.items():
                with self.subTest(case=key):
                    previous, old, original = prior[key]
                    self.assertEqual(c, previous)
                    self.assertEqual(bool(raw.get("unreached")), bool(original.get("unreached")))
                    self.assertNotIn("reason", raw)
                    self.assertNotIn("reverse", row)
                    self.assertEqual(row["original_ticks"], len(raw["frames"]))
                    self.assertEqual(len(original["frames"]), len(raw["frames"]))
                    self.assertIn(row["status"], ("matched", "unreached", "different"))
                    if row["status"] == "matched":
                        self.assertNotIn("unreached", raw)
                    if old["status"] == "matched":
                        self.assertEqual(row["status"], "matched")
                    if row["status"] == "matched":
                        self.assertEqual(row["checked"], len(raw["frames"]))
                        self.assertNotIn("first", row)
                    statuses[old["status"], row["status"]] += 1
        print("Grounded reserve changes", dict(statuses))


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("--previous", type=Path)
    p.add_argument("--reports", type=Path)
    locations, remaining = p.parse_known_args()
    CameraChecks.previous, CameraChecks.reports = locations.previous, locations.reports
    CameraChecks.args, rest = options(remaining)
    unittest.main(argv=[sys.argv[0], *rest])
