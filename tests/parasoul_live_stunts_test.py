"""Audit live guard-switch evidence and independently run native boundary controls."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import parasoul_live_stunts as audit


def require(value, message):
    if not value:
        raise AssertionError(message)


def verify(args):
    folder = args.reports
    report = json.loads((folder / "report.json").read_bytes())
    trials = list(map(json.loads, (folder / "inputs.jsonl").read_bytes().splitlines()))
    require(trials == list(audit.cases(report["character"])) and report["cases"] == 48
            and report["full_panel"] and report["inputs_sha256"] == audit.runner.key(trials), "full input panel")
    require(report["restore_checked"] and report["order_checked"], "restored execution")
    binary, dump = (args.build / f for f in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    require(report["simulator_sha256"] == audit.runner.filia.digest(binary), "host binary identity")
    audit.roster_native.install()
    require(report["reference_hashes"] == audit.dependencies(args, dump), "original dependencies")
    require(report["reference_key"] == audit.runner.key(dict(dependencies=report["reference_hashes"],
            inputs=trials)) and report["launch_source"] == "original camera", "independent reference bank")
    visible = report.get("protocol", "live-stunts-v1") == "live-stunts-v2"
    require(report.get("protocol", "live-stunts-v1") in ("live-stunts-v1", "live-stunts-v2")
            and report["comparison_fields"] == list(audit.VISIBLE if visible else audit.OBSERVED)
            and report["diagnostic_fields"] == ["blockstun", "raw_meter"], "comparison semantics")
    actual, restored = [json.loads((folder / name).read_bytes()) for name in ("host.json", "restored.json")]
    require(report["host_sha256"] == audit.runner.filia.digest(folder / "host.json")
            and report["restored_sha256"] == audit.runner.filia.digest(folder / "restored.json")
            and actual == restored and set(actual) == {c["id"] for c in trials}, "normal and restored playback")
    counts, ticks = Counter(), 0
    for case, row in zip(trials, report["results"], strict=True):
        key = case["id"]
        bank = folder / row["reference_file"]
        require(bank.parent.name == report["reference_key"] and bank.name == audit.runner.key(case) + ".json"
                and row["reference_sha256"] == audit.runner.filia.digest(bank), key + " original file")
        original = json.loads(bank.read_bytes())
        require(row["id"] == key and row["original"] == original["frames"] and row["host"] == actual[key]
                and row["selected"] == original["selected"] and row["branch"] == original["branch"], key)
        require(row["handoff"] == original["handoff"] and row["switch_path"] == original["switch_path"], key)
        require(row["launch"] == original["launch"] == report["host_launch"].get(key, {}), key + " original viewport")
        require(not audit.outcome(case, original), key + " missing requested native outcome")
        require(not audit.first_difference(original["frames"], actual[key], visible) and row["first"] is None
                and row["status"] == "matched" and row["outcome_error"] is None, key + " mismatch")
        require(all(r["life"] == 15500 for r in original["frames"])
                and original["frames"][-1]["blocks"] == 1, key + " live jab")
        if case["meter"] < 100:
            require(len(original["frames"]) == 80 and key not in report["host_launch"], key + " rejection duration")
        else:
            active = [r for r in original["frames"] if r["active"]]
            require(active[0]["tick"] == 35 and active[0]["active"] == case["slot"], key + " handoff")
            require(original["handoff"] == 35 and original["switch_path"] == [523, 532, 532, 532, 533],
                    key + " original stage selector")
            launch, = original["launch"]
            left, right = original["launch"][launch]
            require(int(launch) == 39 and 0 <= left < right <= 3750, key + " original launch environment")
        require(row["checked"] == len(original["frames"]) == len(actual[key]), key + " duration")
        counts[row["status"]] += 1
        ticks += row["checked"]
    require(report["counts"] == counts == {"matched": 48} and report["checked"] == ticks, "report totals")
    if args.evidence:
        evidence = dict(characters={report["character"]: {"team": dict(status="reported", checked=ticks,
            cases=48, counts=dict(counts), gaps=[], evidence=str(folder / "report.json"),
            report_sha256=audit.runner.filia.digest(folder / "report.json"),
            simulator_sha256=report["simulator_sha256"],
            scope="Live jab into Stunt Double, through the configured assist's first record")}})
        audit.runner.save(args.evidence, audit.runner.encode(evidence))
    print(report["character"], dict(counts), ticks, "live guard-switch ticks, restored playback verified")


class NativeLiveBoundary(unittest.TestCase):
    args = None

    def test_earned_guard_and_meter_boundaries(self):
        args = self.args
        oracle = audit.FastRosterReference(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules)
        selected = [c for c in audit.cases() if c["player"] == 1 and c["right"] and
                    (c["meter"], c["opponent"]) in ((99, "filia"), (100, "parasoul"), (500, "filia"))]
        self.assertEqual(len(selected), 6)
        for case in selected:
            with self.subTest(case=case["id"]):
                # Declared independently of any host. The full panel records
                # its actual viewport input separately in its bank key.
                native = audit.original(oracle, case, {39: [1248, 2528]})
                self.assertIsNone(audit.outcome(case, native))
                rows = native["frames"]
                impact = next(r for r in rows if r["blocks"])
                self.assertEqual(impact["tick"], 11 if case["opponent"] == "parasoul" else 9)
                self.assertGreater(impact["blockstun"], 0)
                self.assertGreater(impact["stop"], 0)
                self.assertEqual(rows[0]["blockstun"], 0)
                self.assertEqual(rows[0]["blocks"], 0)
                self.assertEqual(rows[-1]["blocks"], 1)
                if case["meter"] >= 100:
                    self.assertEqual(native["selected"], [[20, case["slot"]]])
                    self.assertEqual(native["handoff"], 35)
                    self.assertEqual(native["switch_path"], [523, 532, 532, 532, 533])
                    self.assertEqual([r["tick"] for r in rows if r["active"]][0], 35)
                    self.assertEqual(rows[-1]["move"], 209 + case["slot"])
                    self.assertEqual(native["branch"][:4], [531, 524, 504, 504])
                else:
                    self.assertEqual(len(rows), 80)


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=audit.ROOT / "build/roster-w53")
    parser.add_argument("--exe", type=Path, default=audit.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=audit.ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=audit.ROOT / "output/native-compare-deps")
    parser.add_argument("--reports", type=Path)
    parser.add_argument("--evidence", type=Path)
    parser.set_defaults(fast=True)
    return parser.parse_known_args()


if __name__ == "__main__":
    args, rest = arguments()
    if args.reports:
        verify(args)
    else:
        NativeLiveBoundary.args = args
        unittest.main(argv=[sys.argv[0], *rest])
