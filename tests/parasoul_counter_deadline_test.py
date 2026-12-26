"""Check restored guard-counter boundary decisions against unchanged original banks."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import parasoul_counter_deadline as deadline
from parasoul_live_stunts_test import require

audit = deadline.audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--exe", type=Path, default=audit.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=audit.ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=audit.ROOT / "output/native-compare-deps")
    parser.set_defaults(fast=True)
    args = parser.parse_args()
    folder = args.reports
    report = json.loads((folder / "report.json").read_bytes())
    trials = list(map(json.loads, (folder / "inputs.jsonl").read_bytes().splitlines()))
    require(trials == list(deadline.cases()) and report["cases"] == 128 and report["full_panel"]
            and report["inputs_sha256"] == audit.runner.key(trials), "complete deadline inputs")
    binary, dump = (args.build / p for p in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    require(report["simulator_sha256"] == audit.runner.filia.digest(binary), "host binary")
    audit.roster_native.install()
    hashes = audit.dependencies(args, dump)
    hashes[Path(deadline.__file__).name] = audit.runner.filia.digest(Path(deadline.__file__))
    require(report["reference_hashes"] == hashes and report["reference_key"] == audit.runner.key(
        dict(dependencies=hashes, inputs=trials)), "original-only reference identity")
    actual, restored = [json.loads((folder / name).read_bytes()) for name in ("host.json", "restored.json")]
    require(report["host_sha256"] == audit.runner.filia.digest(folder / "host.json")
            and report["restored_sha256"] == audit.runner.filia.digest(folder / "restored.json")
            and report["restore_checked"] and report["order_checked"] and actual == restored
            and set(actual) == {c["id"] for c in trials}, "restored decisions")
    old = json.loads((args.before / "report.json").read_bytes()) if args.before else None
    if old:
        require((args.before / "inputs.jsonl").read_bytes() == (folder / "inputs.jsonl").read_bytes()
                and old["counts"] == {"matched": 96, "different": 32}, "frozen baseline identity")
        for dependency in ("SkullGirls.exe", "skullgirls-foit-dump.exe", "characters-foits.gfs"):
            require(old["reference_hashes"][dependency] == hashes[dependency], "pinned original data " + dependency)
    kind_protocol = report.get("protocol") == "live-team-visible-v2"
    if kind_protocol:
        require(report["selection_field"] == "team_action == 1 (pending guard)", "explicit counter observation")
    counts, ticks, prior = Counter(), 0, Counter()
    for pos, (case, result) in enumerate(zip(trials, report["results"], strict=True)):
        key, when = case["id"], case["when"]
        bank = folder / result["reference_file"]
        require(bank.parent.name == report["reference_key"] and bank.name == audit.runner.key(case) + ".json"
                and result["reference_sha256"] == audit.runner.filia.digest(bank), key + " original bank")
        native = json.loads(bank.read_bytes())
        choice = native["decision"]
        target = [] if case["boundary"] == "recovered35" else [[when, case["slot"]]]
        if kind_protocol:
            selected = [[int(r["tick"]), int(r["slot"])] for r in actual[key] if r["team_action"] == 1]
        else:
            selected = [[int(r["tick"]), int(r["slot"])] for r in actual[key] if r["slot"]]
        selected = selected[:1]
        require(result["id"] == key and result["native"] == native and result["host"] == actual[key]
                and result["host_selected"] == selected == choice["selected"] == target
                and result["status"] == "matched" and not result["differences"], key + " decision")
        require(choice["tick"] == when and len(native["frames"]) == when
                and choice["stop"] == (1 if case["boundary"] == "last-stop" else 0)
                and ((choice["stun"] == 0) == (case["boundary"] == "recovered35"))
                and audit.runner.filia.equal(choice["meter"], actual[key][when]["meter"])
                and any(r["blocks"] == 1 and r["guarding"] for r in native["frames"])
                and all(r["life"] == 15500 for r in native["frames"]), key + " earned block and phase")
        if old:
            previous = old["results"][pos]
            require(previous["id"] == key and previous["native"] == native
                    and previous["reference_sha256"] == result["reference_sha256"]
                    and (args.before / previous["reference_file"]).read_bytes() == bank.read_bytes(),
                    key + " original evidence changed")
            require(previous["status"] == ("different" if not target else "matched"), key + " prior grade")
            prior[previous["status"]] += 1
        counts[result["status"]] += 1
        ticks += len(native["frames"])
    require(report["counts"] == counts == {"matched": 128}
            and report["prefix_ticks"] == ticks == 3808 and report["decisions"] == 128, "deadline totals")
    print(dict(counts), ticks, "native prefix ticks and 128 restored counter decisions")
    if old:
        print(dict(prior), "baseline; all original files unchanged")
        if old["reference_hashes"] != hashes:
            print("Reference programs changed; every measured original file was independently regenerated and byte-checked")


if __name__ == "__main__":
    main()
