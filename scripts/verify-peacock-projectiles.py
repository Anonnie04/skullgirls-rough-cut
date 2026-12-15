"""Replay Peacock projectile probes once per fixture and merge by input ID."""

import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import subprocess
import sys

from peacock_projectiles import ROOT, EXT, digest, probes


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=ROOT/"build/parity-release")
    cli.add_argument("--out", type=Path)
    cli.add_argument("--exe", type=Path, default=ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT/"output/native-compare-deps")
    cli.add_argument("--data", type=Path, default=ROOT/"runtime/data02")
    cli.add_argument("--reports-only", action="store_true", help="verify and merge three existing ordered reports")
    cli.add_argument("--fresh", action="store_true")
    args = cli.parse_args()
    if args.fresh and args.reports_only:
        cli.error("--fresh requires replay")
    folder = args.out or args.build
    folder.mkdir(parents=True, exist_ok=True)
    output = folder/"peacock-combined.json"
    output.unlink(missing_ok=True)
    binary = args.build/("peacock-moves-test"+EXT)
    simulator = digest(binary)
    args.fast = True
    dump = args.build/("skullgirls-foit-dump"+EXT)
    runner = importlib.import_module("compare-roster")
    shared = runner.dependencies(args, dump)
    cases = {c.name: c for c in probes()}
    results = {}
    sources = {}
    assigned = set()
    reports = (("extended", "peacock_projectiles", None),
               ("weight", "peacock_weight", {"weight"}),
               ("supers", "peacock_supers", {"lenny", "argus", "goodfellas"}))
    for group, module, labels in reports:
        target = folder/("peacock-"+group)
        script = ROOT/"scripts"/(module+".py")
        if not args.reports_only:
            command = [sys.executable, "-B", script, "--build", args.build, "--out", target,
                       "--exe", args.exe, "--modules", args.modules, "--data", args.data, "--check-order"]
            if args.fresh:
                command.append("--fresh")
            # Both unresolved outcomes and actual differences produce a
            # report. Preserve all of them for the consolidated verdict.
            code = subprocess.run(command, timeout=3600).returncode
            if code not in (0, 1, 2):
                raise RuntimeError(f"{script.name} exited with {code}")
        file = target/"report.json"
        report = json.loads(file.read_text(encoding="utf-8"))
        if report["simulator_sha256"] != simulator or not report["order_checked"]:
            raise ValueError(f"{group} was not order-checked on the selected binary")
        # The super fixture requests the character-scoped roster key,
        # including its point anchors and applicable extension hashes.
        dependencies = runner.dependencies(args, dump, "peacock") if group == "supers" else dict(shared)
        for source in (script, ROOT/"scripts/peacock_projectiles.py", ROOT/"scripts/parasoul_projectiles.py"):
            dependencies[source.name] = digest(source)
        if dependencies != report["reference_hashes"]:
            raise ValueError(f"stale original dependency in {group}")
        selected = {k for k, case in cases.items() if labels is None or case.label in labels}
        rows = {row["id"]: row for row in report["results"]}
        if rows.keys() != selected or len(rows) != len(report["results"]) or len(rows) != report["cases"]:
            raise ValueError(f"unexpected or duplicate input IDs in {group}")
        sources[group] = dict(report=str(file), sha256=digest(file), original_key=report["reference_key"])
        if group == "extended":
            if report["missing_children"]:
                raise ValueError(f"missing attack definitions {report['missing_children']}")
            inventory = report["attack_children"]
        for key, row in rows.items():
            if labels is not None:
                if key in assigned or results[key]["status"] != "unsupported":
                    raise ValueError(f"overlapping native replay for {key}")
                assigned.add(key)
            if row["status"] == "matched" and (not row["host_target_observed"] or not row["rollback_ticks"]
                                                or not row.get("child_samples") or not row["checked"]):
                raise ValueError(f"incomplete evidence for {key}")
            results[key] = dict(row, fixture=group)
    if digest(binary) != simulator:
        raise ValueError("simulation binary changed during verification")
    counts = Counter(r["status"] for r in results.values())
    totals = {field: sum(row.get(field, 0) for row in results.values())
              for field in ("checked", "child_samples", "rollback_ticks")}
    report = dict(cases=len(results), counts=counts, **totals, simulator_sha256=simulator,
                  attack_children=inventory, order_checked=True, sources=sources, results=list(results.values()))
    output.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf-8")
    print(dict(counts), totals, output)
    return 1 if counts["different"] else 2 if counts["unsupported"] else 0


if __name__ == "__main__":
    sys.exit(main())
