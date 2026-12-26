"""Verify the full last-valid live switch panel and its original-only banks."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import parasoul_live_continuations as panel
from parasoul_live_stunts_test import require

audit = panel.audit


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
    trials = [json.loads(line) for line in (folder / "inputs.jsonl").read_bytes().splitlines()]
    require(trials == list(panel.cases()) and report["cases"] == 64 and report["full_panel"]
            and report["inputs_sha256"] == audit.runner.key(trials), "complete continuation inputs")
    binary, dump = (args.build / p for p in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    require(report["simulator_sha256"] == audit.runner.filia.digest(binary), "immutable host binary")
    audit.roster_native.install()
    hashes = panel.dependencies(args, dump)
    require(report["reference_hashes"] == hashes and report["reference_key"] == audit.runner.key(
        dict(dependencies=hashes, inputs=trials)), "independent original reference identity")
    require(report["protocol"] == "live-stunts-v2" and report["comparison_fields"] == list(audit.VISIBLE)
            and report["diagnostic_fields"] == ["blockstun", "raw_meter"]
            and report["launch_source"] == "original camera"
            and report["team_availability_source"] == "0058CE82..0058D05A + 0058D0CB..0058D1F9",
            "native observation semantics")
    host, restored = [json.loads((folder / name).read_bytes()) for name in ("host.json", "restored.json")]
    require(report["host_sha256"] == audit.runner.filia.digest(folder / "host.json")
            and report["restored_sha256"] == audit.runner.filia.digest(folder / "restored.json")
            and report["restore_checked"] and report["order_checked"] and host == restored
            and set(host) == {c["id"] for c in trials}, "complete restored playback")
    counts, ticks = Counter(), 0
    for case, result in zip(trials, report["results"], strict=True):
        key, when, slot = case["id"], case["when"], case["slot"]
        bank = folder / result["reference_file"]
        require(bank.parent.name == report["reference_key"] and bank.name == audit.runner.key(case) + ".json"
                and result["reference_sha256"] == audit.runner.filia.digest(bank), key + " pinned original")
        original = json.loads(bank.read_bytes())
        require(result["id"] == key and result["original"] == original and result["host"] == host[key]
                and result["status"] == "matched" and result["first"] is None
                and not audit.first_difference(original["frames"], host[key], True), key + " full observations")
        require(panel.reached(case, original), key + " actual block, debit, handoff and assist")
        rows, updates = original["frames"], original["team_updates"]
        require(len(rows) == len(host[key]) == result["checked"] == when + 45
                and original["launch"] == report["host_launch"][key]
                and list(original["launch"]) == [str(when + 19)], key + " full duration and native camera")
        require(all(u["health"] == [15500, 15500] for u in updates)
                and all(u["tick"] == i for i, u in enumerate(updates))
                and all(u["reserves"] == [u["point"], u["point"]] for u in updates)
                and all(u["available"][2 - slot] == 1 for u in updates[when:])
                and all(r["point_move"] not in (470, 471, 505, 506) for r in rows[:when + 15]),
                key + " original availability prevents a second buffered tag")
        require(audit.runner.filia.equal(rows[when - 1]["meter"] - 100, rows[when]["meter"])
                and rows[when - 1]["guarding"] and rows[34]["guarding"]
                and not rows[35]["guarding"] and rows[35]["point_move"] in (396, 401),
                key + " original recovery and exact debit")
        counts[result["status"]] += 1
        ticks += result["checked"]
    require(report["counts"] == counts == {"matched": 64} and report["checked"] == ticks == 5024,
            "continuation totals")
    print(dict(counts), ticks, "full continuation ticks; native team availability, visible recovery and restoration verified")


if __name__ == "__main__":
    main()
