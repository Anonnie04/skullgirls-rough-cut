"""Compare signed point-to-point body gaps with the frozen roster fixture.

This experiment never writes to a reference bank or an official report.
Run from the project root using an x86 game installation and the paired trace.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

from roster_incoming_gap import install
from roster_reference_delta import runner, original
from roster_status import read_report


SAMPLES = {"annie": ("s-lk.close", "s-lk.block"),
           "eliza": ("c-hp.close", "c-hp.block", "c-mp-to-c-hp.cancel"),
           "valentine": ("s-alphablade-h.special",)}


def run(args):
    binary = args.build / ("filia-trace" + runner.EXT)
    dump = args.build / ("skullgirls-foit-dump" + runner.EXT)
    digest = runner.filia.digest(binary)
    runner.init_oracle(args.exe, dump, args.data, args.modules, True)
    settings = install(runner.oracle)
    checks = []
    for name, labels in SAMPLES.items():
        rows = list(map(json.loads, (args.reports / name / "inputs.jsonl").read_bytes().splitlines()))
        report = read_report(args.reports, name, rows)
        by_id = {row["id"]: row for row in report["results"]}
        ids = {f"{name}.vs-{opponent}.p{side}.{label}.{facing}"
               for opponent in (name, "filia") for side in (1, 2)
               for facing in ("r", "l") for label in labels}
        cases = [row for row in rows if row["id"] in ids]
        if len(cases) != len(ids):
            raise ValueError(f"Missing controls for {name}")
        play = runner.host(binary, args.data, cases, False)
        restore = runner.host(binary, args.data, cases, True)
        for case in cases:
            key = case["id"]
            result = by_id[key]
            errors = []
            frozen = original(args.cache, case, result, errors)
            # Repeat all scratch operations without publishing the new
            # operand to rule out changes from running the probe itself.
            settings["publish"] = False
            if errors or len(frozen) != len(case["frames"]) or list(runner.oracle.run_case(case)) != frozen:
                raise ValueError(f"Control changed for {key} {errors}")
            settings["publish"] = True
            measured = list(runner.oracle.run_case(case))
            shift = next((i for i, (a, b) in enumerate(zip(frozen, measured, strict=True)) if a != b), None)
            if len(measured) != len(frozen):
                raise ValueError(f"Incomplete measured trace for {key}")
            test = runner.compare(case, play[key], restore[key], measured, None)
            if "rollback" in test:
                raise ValueError(f"Rollback changed for {key}")
            checks.append(dict(id=key, checked=len(measured), shift=shift, first=test.get("first"),
                               measured=runner.key(measured), frozen=runner.key(frozen)))
        print(name, len(cases), "native controls reproduced", flush=True)
    if runner.filia.digest(binary) != digest:
        raise ValueError("Build changed during diagnostic")
    return dict(simulator_sha256=digest, inputs=len(checks), checked=sum(x["checked"] for x in checks),
                original_sha256=runner.filia.digest(args.exe), results=checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=runner.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=runner.ROOT / "output/native-compare-deps")
    parser.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    parser.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    parser.add_argument("--reports", type=Path, required=True)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    evidence = run(args)
    runner.save(args.out, runner.encode(evidence))
    print(evidence["checked"], "ticks", Counter("different" if row["first"] else "equal"
                                               for row in evidence["results"]))
