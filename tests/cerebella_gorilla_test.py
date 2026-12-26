"""Verify legal GorillaThrow captures without relabelling the earlier misses."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import cerebella_gorilla as panel


class InputMatrix(unittest.TestCase):
    def test_three_legal_spacing_families_cover_every_assignment(self):
        cases = list(panel.cases())
        panel.runner.validate(cases)
        self.assertEqual(len(cases), 24)
        self.assertEqual(sum(len(c["frames"]) for c in cases), 9600)
        expected = {(o, p, r) for o in ("cerebella", "filia") for p in (1, 2) for r in (False, True)}
        for gap in (95, 300, 900):
            rows = [c for c in cases if c["gap"] == gap]
            self.assertEqual({(c["opponent"], c["player"], c["facing_right"]) for c in rows}, expected)
            self.assertTrue(all(c["intent"] == ("throw" if gap == 300 else "miss") and
                                c["meter"] == [0, 0] and "setup" not in c for c in rows))


def verify(args):
    runner = panel.runner
    panel.install()
    report = json.loads((args.reports / "report.json").read_bytes())
    cases = list(panel.cases())
    saved = json.loads(zlib.decompress((args.reports / "inputs.z").read_bytes()))
    panel.check(saved == cases and report["inputs_key"] == runner.key(cases), "Changed input cohort")
    panel.check(report["simulator_sha256"] == runner.filia.digest(args.build / "filia-trace.exe"), "Unrelated host")
    panel.check(report["reference_key"] == runner.key(report["reference_hashes"]), "Changed reference identity")
    for source in (Path(panel.__file__), Path(panel.configure.__code__.co_filename)):
        panel.check(report["reference_hashes"][source.name] == runner.filia.digest(source), "Changed fixture helper")
    normal, restored = (json.loads(zlib.decompress((args.reports / (name + ".z")).read_bytes()))
                        for name in ("normal", "restored"))
    previous = json.loads((args.baseline / "cerebella/report.json").read_bytes())
    old_cases = list(map(json.loads, (args.baseline / "cerebella/inputs.jsonl").read_bytes().splitlines()))
    old = {c["id"]: r for c, r in zip(old_cases, previous["results"], strict=True)}
    bank = args.cache / report["reference_key"]
    totals = Counter()
    notes = []
    for case, row in zip(cases, report["results"], strict=True):
        ident = case["id"]
        panel.check(row["id"] == ident, "Changed report order")
        source = bank / (runner.key(case) + ".z")
        panel.check(row["original_sha256"] == runner.filia.digest(source), "Changed original file")
        native, reason = runner.read_trace(source)
        panel.check(not reason and len(native) == 400, "Incomplete original")
        evidence = panel.observed(case, native)
        panel.check(row["original"] == evidence and evidence["recovered"], ident + " changed recovery evidence")
        fresh = runner.compare(case, normal[ident], restored[ident], native, None)
        fresh.update(original_sha256=runner.filia.digest(source), original=evidence,
                     host=panel.observed(case, normal[ident]))
        panel.check(fresh == row, ident + " changed saved comparison")
        if case["gap"] == 300:
            panel.check(evidence["held"] == list(range(16, 125)) and evidence["release"] == 125 and
                        evidence["hits"] == [[16, 1, 15500], [125, 2, 13200]], ident + " changed native catch/release")
            victim = "p2_" if case["player"] == 1 else ""
            panel.check([r[victim + "stop"] for r in native[126:152]] == list(range(25, -1, -1)),
                        ident + " changed native release-pause curve")
            totals["positive"] += 1
        else:
            panel.check(not evidence["held"] and not evidence["hits"], ident + " changed native miss")
            totals["controls"] += 1
        if case["gap"] == 95:
            prior_case, = [c for c in old_cases if c["expected_move"] == 166 and c["player"] == case["player"]
                           and c["opponent"] == case["opponent"] and c["facing_right"] == case["facing_right"]]
            prior = old[prior_case["id"]]
            panel.check(prior["status"] == "unreached" and prior["outcome_error"], "Prior miss was relabelled")
            panel.check(case["frames"][:len(prior_case["frames"])] == prior_case["frames"], "Prior physical inputs changed")
            path = args.originals / prior["reference_bank"] / (runner.key(prior_case) + ".z")
            earlier, stop = runner.read_trace(path)
            panel.check(not stop and len(earlier) == len(prior_case["frames"]), "Incomplete earlier miss")
            for tick, frame in enumerate(earlier):
                panel.check({key: native[tick].get(key) for key in frame} == frame,
                            ident + " changed old miss observation")
            totals["retained_prefix"] += len(earlier)
            notes.append(dict(id=prior_case["id"], status=prior["status"], reason=prior["outcome_error"],
                              reference_bank=prior["reference_bank"], original_sha256=runner.filia.digest(path)))
        if args.require_match:
            panel.check(row["status"] == "matched" and not row.get("first") and not row.get("rollback"),
                        ident + " unresolved comparison")
        totals["checked"] += row["checked"]
    panel.check(totals == dict(positive=8, controls=16, retained_prefix=2136, checked=9600), "Changed coverage")
    panel.check(report["counts"] == Counter(r["status"] for r in report["results"]) and
                report["rollback_differences"] == 0, "Inconsistent result counts or restoration")
    evidence = dict(simulator_sha256=report["simulator_sha256"], report_sha256=runner.filia.digest(args.reports / "report.json"),
                    validator_sha256=runner.filia.digest(Path(__file__)), counts=dict(totals), old_misses=notes)
    if args.out:
        args.out.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print("Verified GorillaThrow", dict(totals), dict(report["counts"]), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    for flag in ("reports", "build", "cache", "out"):
        parser.add_argument("--" + flag, type=Path)
    parser.add_argument("--baseline", type=Path, default=panel.ROOT / "build/roster-first48/commands")
    parser.add_argument("--originals", type=Path, default=panel.ROOT / "build/agent-coverage/p16/reference")
    parser.add_argument("--require-match", action="store_true")
    args, rest = parser.parse_known_args()
    if args.reports:
        panel.check(args.build and args.cache, "Supply --build and --cache for saved comparisons")
        verify(args)
    unittest.main(argv=[sys.argv[0], *rest])
