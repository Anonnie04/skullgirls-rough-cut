"""Validate the original-only bank and full restored late guard-switch replays."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import parasoul_live_boundaries as boundary
from parasoul_live_stunts_test import require

audit = boundary.audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--exe", type=Path, default=audit.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=audit.ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=audit.ROOT / "output/native-compare-deps")
    parser.set_defaults(fast=True)
    args = parser.parse_args()
    folder = args.reports
    report = json.loads((folder / "report.json").read_bytes())
    trials = list(map(json.loads, (folder / "inputs.jsonl").read_bytes().splitlines()))
    require(trials == list(boundary.cases()) and report["cases"] == 32 and report["full_panel"]
            and report["inputs_sha256"] == audit.runner.key(trials), "complete late input panel")
    binary, dump = (args.build / p for p in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    require(report["simulator_sha256"] == audit.runner.filia.digest(binary), "host binary")
    audit.roster_native.install()
    hashes = audit.dependencies(args, dump)
    hashes[Path(boundary.__file__).name] = audit.runner.filia.digest(Path(boundary.__file__))
    require(report["reference_hashes"] == hashes and report["reference_key"] == audit.runner.key(
        dict(dependencies=hashes, inputs=trials)) and report["launch_source"] == "original camera",
        "original-only reference identity")
    visible = report.get("protocol", "live-stunts-v1") == "live-stunts-v2"
    require(report.get("protocol", "live-stunts-v1") in ("live-stunts-v1", "live-stunts-v2")
            and report["comparison_fields"] == list(audit.VISIBLE if visible else audit.OBSERVED)
            and report["diagnostic_fields"] == ["blockstun", "raw_meter"], "observation semantics")
    actual, restored = [json.loads((folder / name).read_bytes()) for name in ("host.json", "restored.json")]
    require(report["host_sha256"] == audit.runner.filia.digest(folder / "host.json")
            and report["restored_sha256"] == audit.runner.filia.digest(folder / "restored.json")
            and report["restore_checked"] and report["order_checked"] and actual == restored
            and set(actual) == {c["id"] for c in trials}, "restored playback")
    counts, ticks = Counter(), 0
    for case, result in zip(trials, report["results"], strict=True):
        key, when, slot = case["id"], case["when"], case["slot"]
        bank = folder / result["reference_file"]
        require(bank.parent.name == report["reference_key"] and bank.name == audit.runner.key(case) + ".json"
                and result["reference_sha256"] == audit.runner.filia.digest(bank), key + " original bank")
        original = json.loads(bank.read_bytes())
        require(result["id"] == key and result["original"] == original and result["host"] == actual[key]
                and not audit.first_difference(original["frames"], actual[key], visible)
                and result["first"] is None and result["status"] == "matched", key + " observations")
        require(original["selected"] == [[when, slot]] and original["handoff"] == when + 15
                and original["switch_path"] == [523, 532, 532, 532, 533]
                and original["branch"][:4] == [531, 524, 504, 504], key + " native command and handoff")
        require(original["launch"] == report["host_launch"][key]
                and list(original["launch"]) == [str(when + 19)], key + " independent viewport")
        rows = original["frames"]
        require(len(rows) == when + 45 == len(actual[key]) == result["checked"]
                and rows[when]["stop"] == 0 and rows[-1]["move"] == 209 + slot
                and rows[-1]["active"] == slot and rows[-1]["blocks"] == 1
                and any(r["guarding"] and r["blocks"] for r in rows[:when])
                and all(r["life"] == 15500 for r in rows), key + " live prerequisites and duration")
        counts[result["status"]] += 1
        ticks += result["checked"]
    require(report["counts"] == counts == {"matched": 32} and report["checked"] == ticks == 2448,
            "late comparison totals")
    print(dict(counts), ticks, "late live guard-switch ticks; original camera and restored playback verified")


if __name__ == "__main__":
    main()
