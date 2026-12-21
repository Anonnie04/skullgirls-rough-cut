"""Validate scope, native inputs, observed holds and supplemental meter diagnostics."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_capture_meter as panel

runner = panel.runner


class TrialChecks(unittest.TestCase):
    def test_physical_prefix(self):
        case = dict(character="eliza", opponent="filia", player=1, facing_right=True, gap=95,
                    meter=[0, 0], frames=[[0, 0], [145, 0]])
        full = dict(case, frames=case["frames"] + [[0, 0]], expected_move=155)
        self.assertTrue(panel.prefix_of(case, full))
        self.assertFalse(panel.prefix_of(full, case))
        for key, value in (("player", 2), ("character", "painwheel"), ("opponent", "eliza"),
                           ("gap", 96), ("x", 200), ("meter", [500, 500]), ("facing_right", False),
                           ("frames", [[0, 0], [144, 0]])):
            self.assertFalse(panel.prefix_of(dict(case, **{key: value}), full))

    def test_zero_meter_requires_holder(self):
        c = dict(id="miss", player=2, frames=[[0, 0]])
        rows = [dict(meter=0, p2_meter=0, holding=1, p2_holding=0)]
        self.assertEqual(panel.evaluate(c, rows, None, None, None)["status"], "unreached")
        self.assertEqual(panel.evaluate(c, rows, "incomplete", None, None)["status"], "unsupported")
        with self.assertRaisesRegex(ValueError, "Invalid zero-meter"):
            panel.evaluate(c, [dict(rows[0], p2_meter=1)], None, None, None)

    def test_meter_rejection_and_restore(self):
        c = dict(id="release", player=1, opponent="filia", intent="throw", expected_move=167,
                 category="throw", facing_right=True, frames=[[0, 0]] * 3)
        rows = [dict(move=20 if i == 0 else 167, p2_move=20, tick=i, meter=5 if i else 0,
                     p2_meter=5 if i else 0, holding=int(i == 1), hits=int(i == 2),
                     p2_life=15500 if i < 2 else 15000, blocked=0) for i in range(3)]
        broken = [dict(r) for r in rows]
        broken[1]["p2_meter"] = 0
        self.assertEqual(panel.evaluate(c, rows, None, rows, rows)["status"], "matched")
        diff = panel.evaluate(c, rows, None, broken, broken)
        self.assertEqual(diff["first"]["differences"], {"p2_meter": [5, 0]})
        self.assertEqual(diff["original_meter"], [[0, 0, 0], [1, 5, 5]])
        self.assertEqual(panel.evaluate(c, rows, None, rows, broken)["rollback"]["tick"], 1)


class ReportChecks(unittest.TestCase):
    reports = None
    require_matched = False
    cache = None

    def test_all_reports(self):
        if self.reports is None:
            self.skipTest("Pass --reports to audit the complete 17-fighter run")
        root = self.reports
        cache = self.cache or root / ".reference"
        counts = Counter()
        host_hashes = set()
        for name in panel.CHARACTERS:
            report = json.loads((root / (name + ".json")).read_bytes())
            host_hashes.add(report["simulator_sha256"])
            self.assertEqual(name, report["character"])
            inputs = list(map(json.loads, (root / (name + ".jsonl")).read_bytes().splitlines()))
            runner.validate(inputs)
            self.assertEqual(runner.key(inputs), report["inputs_key"])
            self.assertEqual(runner.key(report["reference_hashes"]), report["reference_key"])
            self.assertEqual(report["reference_hashes"]["roster_capture_meter.py"],
                             runner.filia.digest(Path(panel.__file__)))
            self.assertEqual(report["cases"], 24)
            self.assertEqual(len(report["results"]), 24)
            self.assertEqual(report["rollback_differences"], 0)
            self.assertEqual(report["no_hold"], [])
            self.assertEqual(report["counts"], Counter(r["status"] for r in report["results"]))
            diagnostic = report["active_misses"]
            self.assertEqual(len(diagnostic), 8 if name in ("painwheel", "eliza") else 0)
            if self.require_matched:
                self.assertEqual(report["counts"], {"matched": 24})
                self.assertEqual(report["diagnostic_failures"], 0)
            bank = cache / report["reference_key"]
            lookup = {c["id"]: c for c in inputs}
            for case, result in zip(inputs, report["results"] + diagnostic, strict=True):
                with self.subTest(case=case["id"]):
                    ident = case["id"]
                    self.assertEqual(result["id"], ident)
                    self.assertEqual(case["meter"], [0, 0])
                    self.assertEqual(case["character"], name)
                    self.assertIn(case["opponent"], (name, "filia"))
                    self.assertEqual(case["intent"], "throw")
                    original = report["baseline"][ident]
                    self.assertTrue(original["held_ticks"])
                    self.assertEqual(runner.key(dict(case, meter=[500, 500])), original["input_key"])
                    if original["status"] == "unreached":
                        source = lookup[result["prefix_of"]]
                        self.assertTrue(panel.prefix_of(case, source))
                        self.assertIn(result, diagnostic)
                        counts["diagnostics"] += 1
                    else:
                        source = case
                        self.assertEqual(original["status"], "matched")
                        self.assertNotIn(result, diagnostic)
                        counts["cases"] += 1
                        counts["ticks"] += result["checked"]
                    item = bank / (runner.key(source) + ".z")
                    self.assertEqual(result["original_file"], item.name)
                    self.assertEqual(result["original_sha256"], runner.filia.digest(item))
                    rows, reason = runner.read_trace(item)
                    self.assertIsNone(reason)
                    rows = rows[:len(case["frames"])]
                    self.assertEqual(len(rows), len(case["frames"]))
                    self.assertEqual(result["checked"], len(rows))
                    self.assertTrue(result["held_ticks"])
                    self.assertEqual(result["held_ticks"], panel.holding(case, rows))
                    self.assertEqual(result["original_meter"], panel.transitions(rows))
                    self.assertEqual(result["original_meter"][0], [0, 0, 0])
                    self.assertIsNone(result["reason"])
                    self.assertNotIn("rollback", result)
                    if self.require_matched:
                        self.assertNotIn("first", result)
                        self.assertEqual(result["differing_fields"], {})
        self.assertEqual(counts, dict(cases=408, ticks=70888, diagnostics=16))
        self.assertEqual(len(host_hashes), 1)
        self.assertNotIn(None, host_hashes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--reports", type=Path)
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--require-matched", action="store_true")
    args, rest = parser.parse_known_args()
    if args.require_matched and not args.reports:
        parser.error("--require-matched needs --reports")
    ReportChecks.reports = args.reports
    ReportChecks.require_matched = args.require_matched
    ReportChecks.cache = args.cache
    unittest.main(argv=[sys.argv[0], *rest])
