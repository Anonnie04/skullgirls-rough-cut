"""Validate Umbrella's original branch evidence and replay the complete host matrix."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import umbrella_transition_audit as suite
from roster_command_review import classify
from roster_first_pass import save_json, save_rows
from roster_inventory import load_table
from roster_status import gameplay_match

runner = suite.runner


def require(ok, reason):
    if not ok:
        raise AssertionError(reason)


def verify(args):
    cases = [json.loads(line) for line in (args.reports / "inputs.jsonl").read_bytes().splitlines()]
    report = json.loads((args.reports / "report.json").read_bytes())
    require(cases == list(suite.generate()) and len(cases) == 176, "full original input matrix")
    require(report["inputs"] == runner.key(cases), "input identity")
    binary = args.build / "filia-trace.exe"
    dump = args.build / "skullgirls-foit-dump.exe"
    require(report["simulator_sha256"] == runner.filia.digest(binary), "host identity")
    args.fast = True
    suite.roster_native.install()
    sources = runner.dependencies(args, dump, "umbrella")
    for filename in (suite.__file__, suite.host.__code__.co_filename):
        path = Path(filename)
        sources[path.name] = runner.filia.digest(path)
    require(report["reference_hashes"] == sources and report["reference_key"] == runner.key(sources),
            "original executable, tables and fixture identity")
    table = load_table("umbrella", dump, args.data)
    direct = suite.host(binary, args.data, cases, False)
    restored = suite.host(binary, args.data, cases, True)
    results = report["results"]
    require(len(results) == report["cases"] == len(cases), "result count")
    require(report["counts"] == Counter(row["status"] for row in results), "result grades")
    require(report["ticks"] == sum(len(c["frames"]) for c in cases) == 33936, "complete timeline")
    observed = []
    for case, row in zip(cases, results, strict=True):
        path = args.cache / report["reference_key"] / (runner.key(case) + ".z")
        frames, events = json.loads(zlib.decompress(path.read_bytes()))
        require(row["id"] == case["id"] and row["native"] == runner.key(frames)
                and row["select"] == events and len(frames) == row["checked"] == len(case["frames"]),
                case["id"] + " raw original timeline")
        selected = any(target == case["primary_target"] for _, _, target in events)
        require(selected == row["target_selected"], case["id"] + " input destination")
        replay = runner.compare(case, direct[case["id"]], restored[case["id"]], frames, None)
        replay.update(native=runner.key(frames), select=events, target_selected=selected)
        if replay["status"] == "matched" and not selected:
            replay.update(status="unreached", reason="original did not select requested input destination")
        require(row == replay, case["id"] + " ordinary and restored report identity")
        require(gameplay_match(row) or args.allow_differences, case["id"] + " ordinary and restored gameplay")
        for tick, source, target in events:
            require(0 <= tick < len(frames) and 0 <= source < len(table["moves"])
                    and 0 <= target < len(table["moves"]), case["id"] + " native selector bounds")
        observed.append(row)
    require(runner.filia.digest(binary) == report["simulator_sha256"], "host changed during replay")
    if args.review:
        inventory = json.loads((args.review / "umbrella/inventory.json").read_bytes())
        destinations = {row["target"]: row for row in inventory["destinations"]}
        rows = []
        for item in classify(args.review, "umbrella"):
            target = item["target"]
            require(table["moves"][target]["name"] == item["name"], "installed input inventory")
            examples = []
            for row in observed:
                if not gameplay_match(row):
                    continue
                for tick, source, chosen in row["select"]:
                    if chosen != target:
                        continue
                    ordinals = [link[1] for link in destinations[target]["links"] if link[0] == source]
                    if ordinals:
                        require(all(table["moves"][source]["transitions"][i]["target"] == target
                                    for i in ordinals), "original input source ordinals")
                        examples.append(dict(case=row["id"], tick=tick, source=source,
                                             candidate_input_ordinals=ordinals))
            rows.append(dict(item, audit_evidence="point selector" if examples else "still needs separate evidence",
                             audit_examples=examples))
        save_rows(args.reports / "review.jsonl", rows)
        save_json(args.reports / "review-summary.json", dict(
            character="umbrella", simulator_sha256=report["simulator_sha256"],
            destinations=len(destinations), residual=len(rows),
            input_links=inventory["input_links"],
            observed=Counter(row["audit_evidence"] for row in rows),
            note="Candidate ordinals preserve all matching source links. A destination observation does not prove a particular ordinal."))
    print(len(cases), "complete original comparisons;", report["counts"], report["ticks"],
          "ticks; ordinary and restored host verified")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--reports", type=Path, required=True)
    cli.add_argument("--cache", type=Path, required=True)
    cli.add_argument("--review", type=Path)
    cli.add_argument("--allow-differences", action="store_true",
                     help="Validate a historical failing build without accepting it as gameplay parity")
    cli.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=runner.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=runner.ROOT / "output/native-compare-deps")
    verify(cli.parse_args())


if __name__ == "__main__":
    main()
