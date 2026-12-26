"""Validate native point/tag boundaries without claiming the later full swap."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import parasoul_recovered_tags as panel
from parasoul_live_stunts_test import require

audit = panel.audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--native-only", action="store_true")
    parser.add_argument("--exe", type=Path, default=audit.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=audit.ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=audit.ROOT / "output/native-compare-deps")
    parser.set_defaults(fast=True)
    args = parser.parse_args()
    folder = args.reports
    report = json.loads((folder / "report.json").read_bytes())
    trials = [json.loads(line) for line in (folder / "inputs.jsonl").read_bytes().splitlines()]
    require(trials == list(panel.cases()) and report["cases"] == 128 and report["full_panel"]
            and report["inputs_sha256"] == audit.runner.key(trials), "complete recovered-tag inputs")
    binary, dump = (args.build / p for p in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    audit.roster_native.install()
    hashes = panel.dependencies(args, dump)
    require(report["reference_hashes"] == hashes and report["reference_key"] == audit.runner.key(
        dict(dependencies=hashes, inputs=trials)), "original-only identity")
    require(report["protocol"] == "live-team-visible-v2" and report["comparison_fields"] == list(panel.FIELDS)
            and report["phase"] == "after point update, before active-role dispatch"
            and report["native_only"] == args.native_only, "bounded selection phase")
    if not args.native_only:
        host, restored = [json.loads((folder / name).read_bytes()) for name in ("host.json", "restored.json")]
        require(report["simulator_sha256"] == audit.runner.filia.digest(binary)
                and report["host_sha256"] == audit.runner.filia.digest(folder / "host.json")
                and report["restored_sha256"] == audit.runner.filia.digest(folder / "restored.json")
                and report["restore_checked"] and host == restored
                and set(host) == {c["id"] for c in trials}, "host identity and restored playback")
    else:
        require(report["simulator_sha256"] is None and not report["restore_checked"],
                "native-only report carries no host credit")
    counts, ticks, tags = Counter(), 0, 0
    grade = "native-measured" if args.native_only else "matched"
    for case, result in zip(trials, report["results"], strict=True):
        key, when, slot = case["id"], case["when"], case["slot"]
        bank = folder / result["reference_file"]
        require(bank.parent.name == report["reference_key"] and bank.name == audit.runner.key(case) + ".json"
                and result["reference_sha256"] == audit.runner.filia.digest(bank), key + " native bank")
        original = json.loads(bank.read_bytes())
        require(result["id"] == key and result["original"] == original and result["status"] == grade
                and result["first"] is None and panel.reached(case, original), key + " original command")
        require(result["checked"] == len(original["frames"]) == when + 1, key + " complete prefix")
        if case["regular_expected"]:
            updates = original["team_updates"]
            events = [e for e in original["point_selections"] if e["tick"] == when]
            require(updates[-1]["point"] == 1 and updates[-1]["available"] == [1, 1]
                    and events and all(e["stun"] == 0 and e["stop"] == 0 for e in events)
                    and original["frames"][-1]["point_pose"] == 2,
                    key + " native recovered TagOut state")
            tags += 1
        if not args.native_only:
            require(result["host"] == host[key] and not panel.difference(original, host[key])
                    and host[key][-1]["slot"] == original["team_updates"][-1]["request"]
                    and host[key][-1]["team_action"] == (2 if case["regular_expected"] else 0),
                    key + " point observations and selected reserve")
        counts[result["status"]] += 1
        ticks += result["checked"]
    require(report["counts"] == counts == {grade: 128} and report["checked"] == ticks == 4000 and tags == 64,
            "recovered-tag totals and low-meter/frozen/stunned controls")
    print(dict(counts), ticks, "point-prefix ticks;", tags, "ordinary tag selections; later active-role dispatch remains separate")


if __name__ == "__main__":
    main()
