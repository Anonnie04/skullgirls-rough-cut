"""Comparison failures must stay failures even if traces end at the mismatch."""
import importlib.util
import json
import math
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

scripts = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(scripts))
spec = importlib.util.spec_from_file_location("compare_filia", scripts / "compare-filia.py")
compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare)
spec = importlib.util.spec_from_file_location("verify_filia", scripts / "verify-filia.py")
verify = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verify)


class ComparisonTest(unittest.TestCase):
    def setUp(self):
        self.case = dict(id="jab", category="whiff", frames=[[0, 0], [16, 0]], facing_right=True,
                         gap=780, opponent="filia", expected_move=97)
        self.frames = [dict(tick=0, move=20, pose=2), dict(tick=1, move=97, pose=198)]

    def test_matched(self):
        out = compare.compare(self.case, self.frames, self.frames, None)
        self.assertEqual((out["status"], out["checked"]), ("matched", 2))

    def test_changed_last_tick(self):
        actual = [*self.frames[:1], dict(self.frames[1], pose=199)]
        out = compare.compare(self.case, actual, self.frames, None)
        self.assertEqual(out["status"], "different")
        self.assertEqual(out["first"]["tick"], 1)
        self.assertEqual(out["first"]["differences"], {"pose": [198, 199]})
        self.assertEqual(out["first"]["inputs"][-1], [16, 0])

    def test_incomplete_reference(self):
        with self.assertRaises(ValueError):
            compare.compare(self.case, self.frames, self.frames[:1], None)
        out = compare.compare(self.case, self.frames, self.frames[:1], "cannot continue")
        self.assertEqual((out["status"], out["checked"]), ("unsupported", 1))
        out = compare.compare(self.case, self.frames, [dict(self.frames[0], pose=3)], "unsupported")
        self.assertEqual(out["status"], "different")

    def test_unreached_command(self):
        case = dict(self.case, expected_move=98)
        self.assertEqual(compare.compare(case, self.frames, self.frames, None)["status"], "unreached")

    def test_float32(self):
        self.assertTrue(compare.equal(0.1, 0.10000000149011612))
        self.assertFalse(compare.equal(1.0, 1 + 2**-23))
        with self.assertRaises(ValueError):
            compare.equal(math.inf, math.inf)

    def test_corner_start(self):
        for right, x in ((True, 3480), (False, 165)):
            case = dict(self.case, facing_right=right, x=x, gap=95)
            compare.validate([case])
            self.assertIn(f" @{x} ", next(compare.serialize([case])))
        for x in (-1, 3200, 0.5, False):
            with self.assertRaises(ValueError):
                compare.validate([dict(self.case, x=x)])

    def test_recovery_start(self):
        seeded = dict(self.case, x=165, gap=95, recovery_source=239)
        compare.validate([seeded])
        self.assertIn(" @165 R239 0 0 16 0", next(compare.serialize([seeded])))
        for source in (20, 0, 239.0, -1, None):
            with self.assertRaises(ValueError):
                compare.validate([dict(seeded, recovery_source=source)])

    def test_reference_cache(self):
        args = SimpleNamespace(fresh=False, jobs=1)
        frames = [dict.fromkeys(compare.REQUIRED, 0) | f for f in self.frames]
        with tempfile.TemporaryDirectory() as directory:
            bank = Path(directory)

            def collect(case):
                probes = json.dumps(case) + "\n"
                return compare.collect_references(None, [case], probes, bank, args, None)

            with patch.object(compare, "reference", return_value=(frames, None)) as fresh:
                first, reused, workers = collect(self.case)
                self.assertEqual((reused, workers), (0, 1))
                second, reused, workers = collect(self.case)
                self.assertEqual((reused, workers, first), (1, 0, second))
                collect(dict(self.case, frames=[[1, 0], [16, 0]]))
                self.assertEqual(fresh.call_count, 2)
                for path in bank.glob("*.json"):
                    path.write_text('[[{"tick": 0}], null]', encoding="utf-8")
                with self.assertRaises(ValueError):
                    collect(self.case)
                args.fresh = True
                self.assertEqual(collect(self.case)[0], first)
                self.assertEqual(fresh.call_count, 3)

    def test_invalid_streams(self):
        for data in ([], [self.case, self.case], [dict(self.case, frames=[[1]])],
                     [dict(self.case, frames=[[0, -1]])], [dict(self.case, id="bad id")]):
            with self.assertRaises(ValueError):
                compare.validate(data)
        for raw in (b"id\ttick\njab\t1\n", b"id\ttick\njab\t0\n",
                    b"id\ttick\njab\t0\njab\t1\njab\t2\n"):
            with self.assertRaises(ValueError):
                compare.parse(raw, [self.case])


class FirstPassTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        counts = patch.object(verify, "COMBAT_CASES", dict(neutral=2, prepared_recovery=0))
        counts.start()
        self.addCleanup(counts.stop)
        self.folder = Path(directory.name)
        self.rows = [dict(id="jab." + side, facing_right=side == "r", opponent="filia") for side in "rl"]
        self.report = dict(results=[dict(id=r["id"], category="close", status="matched",
                                         recovery_source=None, frames=1, checked=1) for r in self.rows],
                           compared_fields=["hits", "blocked"], order_checked=True,
                           simulator_sha256="simulator", reference_key="reference", reused_cases=0)
        self.traces = {r["id"]: [[dict(hits=1, blocked=0)], None] for r in self.rows}

    def summarize(self):
        (self.folder / "inputs.jsonl").write_text("".join(json.dumps(r) + "\n" for r in self.rows))
        (self.folder / "report.json").write_text(json.dumps(self.report))
        (self.folder / "reference.json").write_text(json.dumps(dict(cases=self.traces)))
        return verify.combat_summary(self.folder)

    def test_count_only_mirrors(self):
        self.assertEqual(self.summarize()["facings"], dict(left=1, right=1))
        self.rows[0]["opponent"] = "another_fighter"
        with self.assertRaisesRegex(ValueError, "opponent"):
            self.summarize()

    def test_both_facings_required(self):
        self.rows[1]["facing_right"] = True
        with self.assertRaisesRegex(ValueError, "facings"):
            self.summarize()
        self.report["results"].pop()
        with self.assertRaisesRegex(ValueError, "submitted inputs"):
            self.summarize()

    def test_equal_misses_cannot_pass_a_contact_probe(self):
        self.traces["jab.r"][0][0]["hits"] = 0
        with self.assertRaisesRegex(ValueError, "intended hits"):
            self.summarize()
        self.report["results"][0]["category"] = "block"
        with self.assertRaisesRegex(ValueError, "intended blocked"):
            self.summarize()

    def test_missing_whole_pair(self):
        with patch.dict(verify.COMBAT_CASES, neutral=4):
            with self.assertRaisesRegex(ValueError, "input count"):
                self.summarize()

    def test_host_only_contact_on_a_miss(self):
        for r in self.report["results"]:
            r["category"] = "whiff"
        path = self.folder / "recomp.tsv"
        header = "id\ttick\thits\tblocked\njab.r\t0\t0\t0\n"
        path.write_text(header)
        with self.assertRaisesRegex(ValueError, "Missing frames"):
            self.summarize()
        path.write_text(header + "jab.l\t0\t0\t1\n")
        with self.assertRaisesRegex(ValueError, "Unexpected contact"):
            self.summarize()
        path.write_text(header + "jab.l\t0\t0\t0\n")
        self.assertEqual(self.summarize()["verified_misses"], 2)


if __name__ == "__main__":
    unittest.main()
