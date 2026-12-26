"""Verify complete Umbrella guard-switch entry evidence and repeat rollback."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import umbrella_live_stunts as umbrella
from roster_first_pass import save_json

suite = umbrella.suite
runner = suite.runner


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--exe", type=Path, default=suite.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=suite.ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=suite.ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    args.fast = True
    args.character = "umbrella"
    suite.roster_native.install()
    report = json.loads((args.reports / "report.json").read_bytes())
    cases = [json.loads(line) for line in (args.reports / "inputs.jsonl").read_bytes().splitlines()]
    require(cases == list(umbrella.cases()) and len(cases) == 48, "full physical-input matrix")
    require(report["character"] == "umbrella" and report["full_panel"] and report["protocol"] == "live-stunts-v2",
            "visible point observer")
    binary = args.build / "filia-trace.exe"
    dump = args.build / "skullgirls-foit-dump.exe"
    digest = runner.filia.digest(binary)
    sources = umbrella.dependencies(args, dump)
    require(report["simulator_sha256"] == digest and report["reference_hashes"] == sources,
            "immutable host and original dependency identities")
    require(report["reference_key"] == runner.key(dict(dependencies=sources, inputs=cases))
            and report["inputs_sha256"] == runner.key(cases), "original bank identity")
    require(report["comparison_fields"] == list(suite.VISIBLE)
            and report["restore_checked"] and report["order_checked"], "complete observation protocol")
    actual, edges = suite.host(binary, args.data, cases, visible=True)
    restored, reverse_edges = suite.host(binary, args.data, list(reversed(cases)), True, visible=True)
    require(actual == restored and edges == reverse_edges == report["host_launch"], "restored host timelines")
    require(runner.filia.digest(args.reports / "host.json") == report["host_sha256"]
            and runner.filia.digest(args.reports / "restored.json") == report["restored_sha256"], "saved host files")
    require(actual == json.loads((args.reports / "host.json").read_bytes())
            and restored == json.loads((args.reports / "restored.json").read_bytes()), "repeat execution")
    rows = report["results"]
    require(len(rows) == 48 and report["counts"] == Counter(row["status"] for row in rows) == {"matched": 48},
            "positive outcomes and legal rejections")
    accepted, rejected, ticks = 0, 0, 0
    selection = Counter()
    for case, row in zip(cases, rows, strict=True):
        path = args.reports / row["reference_file"]
        require(runner.filia.digest(path) == row["reference_sha256"], "unchanged original " + case["id"])
        native = json.loads(path.read_bytes())
        original, host = native["frames"], actual[case["id"]]
        require(row["id"] == case["id"] and row["original"] == original and row["host"] == host,
                "complete stored observations " + case["id"])
        require(umbrella.outcome(case, native) is None and suite.first_difference(original, host, True) is None,
                "live guard switch " + case["id"])
        require(row["first"] is None and row["outcome_error"] is None
                and row["checked"] == len(original) == len(host), "full timeline " + case["id"])
        require(native["launch"] == edges.get(case["id"], {}), "independent native camera " + case["id"])
        if case["meter"] < 100:
            rejected += 1
            require(len(original) == len(case["keys"]), "complete rejected recovery")
        else:
            accepted += 1
            require(native["handoff"] > case["when"] and native["branch"]
                    and native["selected"] == [[case["when"], case["slot"]]], "funded handoff")
            selection[case["slot"]] += 1
        ticks += len(original)
    require((accepted, rejected, selection) == (32, 16, {1: 16, 2: 16}) and ticks == report["checked"],
            "complete low-meter and funded slot controls")
    require(digest == runner.filia.digest(binary) and sources == umbrella.dependencies(args, dump),
            "dependencies stayed unchanged")
    evidence = dict(character="umbrella", scope="earned blockstun through incoming assist entry",
                    simulator_sha256=digest, report_sha256=runner.filia.digest(args.reports / "report.json"),
                    inputs_sha256=report["inputs_sha256"], reference_key=report["reference_key"],
                    cases=48, accepted=accepted, rejected=rejected, ticks=ticks,
                    visible_point_checked=True, ordinary_and_restored_repeated=True,
                    full_assist_recovery_checked=False, wider_first_pass_complete=False)
    save_json(args.reports / "evidence.json", evidence)
    print(accepted, "funded live guard switches;", rejected, "legal low-meter rejections;", ticks,
          "original ticks; complete visible point and rollback comparisons")


if __name__ == "__main__":
    main()
