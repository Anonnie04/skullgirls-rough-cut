"""Check the Parasoul resource matrix and its independently measured observations."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import parasoul_resources as resources
from filia_inventory import mirror

runner = resources.runner


class ResourceInputs(unittest.TestCase):
    def test_matrix(self):
        cases = list(resources.scenarios())
        runner.validate(cases)
        self.assertEqual(len(cases), 216)
        self.assertEqual(Counter(c["category"] for c in cases),
                         dict(rotation=24, charge=144, locked=24, rearmed=24))
        self.assertEqual(sum(len(c["frames"]) for c in cases), 38056)
        for start in range(0, len(cases), 8):
            group = cases[start:start+8]
            self.assertEqual(len({(c["player"], c["facing_right"], c["opponent"]) for c in group}), 8)
            masks = [r[0] for r in group[0]["frames"]]
            for c in group:
                side = c["player"] - 1
                self.assertIn(c["opponent"], ("parasoul", "filia"))
                self.assertEqual(c["meter"], [0, 0])
                self.assertFalse(any(r[1-side] for r in c["frames"]))
                direction = c["facing_right"] == (side == 0)
                self.assertEqual([r[side] for r in c["frames"]],
                                 masks if direction else list(map(mirror, masks)))

    def test_charge_edges(self):
        for direction, key, target in resources.CHARGES:
            pair = [c for c in resources.scenarios()
                    if c["category"] == "charge" and c["expected_move"] == target and
                    c["player"] == 1 and c["facing_right"] and c["opponent"] == "filia"]
            self.assertEqual([r["intent"] for r in pair], ["reject", "move"])
            for length, c in zip((35, 36), pair, strict=True):
                masks = [q[0] for q in c["frames"]]
                self.assertEqual(masks[:length + 4], [0] * 4 + [direction] * length)
                self.assertEqual(masks[length + 4], (2 if direction == 1 else 8) | key)
                self.assertFalse(any(masks[length + 5:]))

    def test_instrument_scope(self):
        p = resources.roster_projectiles
        entities = resources.roster_entities
        saved = p._COUNT, p._Batch.publish, entities._Child.tick
        with self.assertRaisesRegex(RuntimeError, "interrupted"):
            with resources.instruments():
                self.assertEqual(p._COUNT, 18)
                self.assertIsNot(p._Batch.publish, saved[1])
                self.assertIsNot(entities._Child.tick, saved[2])
                raise RuntimeError("interrupted")
        self.assertEqual(saved, (p._COUNT, p._Batch.publish, entities._Child.tick))

    def test_lock_requires_transition(self):
        for category in ("locked", "rearmed"):
            case = next(c for c in resources.scenarios()
                        if c["player"] == 2 and c["category"] == category and c["expected_move"] == 215)
            finish = len(case["frames"]) - 7
            rows = [dict(p2_move=215 if i == 40 else 20, p2_egret_lock=int(i >= 40))
                    for i in range(len(case["frames"]))]
            if category == "rearmed":
                rows[finish]["p2_move"] = 215
                rows[finish-1]["p2_egret_lock"] = 0
            self.assertTrue(resources.verify(case, rows))
            rows[finish-1]["p2_egret_lock"] ^= 1
            self.assertFalse(resources.verify(case, rows))


class Measurements(unittest.TestCase):
    report = None
    require_matched = False

    def test_signed_bank(self):
        if self.report is None:
            self.skipTest("Pass --reports pointing to one measured Parasoul resource directory")
        root = self.report
        report = json.loads((root / "report.json").read_bytes())
        cases = list(resources.scenarios())
        self.assertEqual(report["inputs_key"], runner.key(cases))
        self.assertEqual(cases, list(map(json.loads, (root / "inputs.jsonl").read_bytes().splitlines())))
        self.assertEqual(runner.key(report["reference_hashes"]), report["reference_key"])
        self.assertEqual(report["reference_hashes"]["parasoul_resources.py"],
                         runner.filia.digest(Path(resources.__file__)))
        self.assertEqual(report["checked"], report["frames"])
        self.assertEqual(report["rollback_differences"], 0)
        if self.require_matched:
            self.assertEqual(report["counts"], {"matched": len(cases)})
        bank = root / "original" / report["reference_key"]
        for case, result in zip(cases, report["results"], strict=True):
            with self.subTest(case=case["id"]):
                self.assertEqual(case["id"], result["id"])
                self.assertIsNone(result["reason"])
                self.assertNotIn("outcome_error", result)
                self.assertNotIn("rollback", result)
                self.assertIn(result["status"], ("matched", "different"))
                self.assertEqual(result["status"] == "different", "first" in result)
                item = bank / (runner.key(case) + ".z")
                self.assertEqual(runner.filia.digest(item), result["original_sha256"])
                rows, reason = runner.read_trace(item)
                self.assertIsNone(reason)
                self.assertEqual(len(rows), len(case["frames"]))
                self.assertEqual(len(rows), result["checked"])
                self.assertTrue(all(resources.REQUIRED <= r.keys() for r in rows))
                self.assertTrue(resources.verify(case, rows))
                self.check_transitions(case, rows)

    def check_transitions(self, case, rows):
        who, other = ("", "p2_") if case["player"] == 1 else ("p2_", "")
        if case["category"] == "rotation":
            born = [i for i in range(1, len(rows))
                    if rows[i][who+"tear_count"] != rows[i-1][who+"tear_count"]]
            self.assertEqual(len(born), 9)
            self.assertEqual(rows[200][who+"meter"], 4.5)
            hits = [(i, r[other+"life"]) for i, r in enumerate(rows)
                    if i and r[who+"hits"] != rows[i-1][who+"hits"]]
            if case["frames"][6][case["player"]-1] & 512:
                self.assertEqual(hits, [(346, 15100), (357, 14500), (358, 13900)])
                balances = (12.972221374511719, 2.7430553436279297)
            else:
                self.assertEqual(hits, [])
                balances = (4.5, 0)
            self.assertEqual((rows[-1][who+"meter"], rows[-1][other+"meter"]), balances)
            for index, tick in enumerate(born):
                body = f"{who}tear_{min(index, 3)}_"
                self.assertEqual(rows[tick][body+"move"], 0)
                self.assertEqual(rows[tick][body+"limit"], index + 3)
                self.assertEqual(rows[tick][body+"slot"], index % 7)
                if index >= 3:
                    self.assertIn(rows[tick+1][who+"tear_0_move"], (7, 14))
            return
        if case["intent"] == "reject":
            self.assertFalse(any(r[who+"move"] == case["expected_move"] for r in rows))
            return
        self.assertEqual(rows[40][who+"meter"], 2.5)
        if case["expected_move"] == 217:
            # No s.Hit award when the authored capture itself gives meter.
            entry = next(i for i, row in enumerate(rows) if row[who+"hits"] == 1)
            for r in rows[entry:]:
                self.assertEqual((r[who+"meter"], r[other+"meter"]),
                                 (6.666666507720947, 4.166666507720947))
            self.assertEqual(rows[-1][other+"life"], 15000)
            self.assertEqual(rows[-1][who+"hits"], 2)
        if case["category"] == "rearmed" and case["expected_move"] in (215, 216):
            locks = [q[who+"egret_lock"] for q in rows]
            unlock = next(i for i in range(41, len(rows)) if not locks[i])
            self.assertEqual(unlock, 293 if case["expected_move"] == 215 else 319)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--reports", type=Path)
    parser.add_argument("--require-matched", action="store_true")
    args, rest = parser.parse_known_args()
    if args.require_matched and not args.reports:
        parser.error("--require-matched needs --reports")
    Measurements.report = args.reports
    Measurements.require_matched = args.require_matched
    unittest.main(argv=[sys.argv[0], *rest])
