"""Audit every raw head-cycle field, retaining initial and later mismatches."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path

import msfortune_head_cycle as cycle


def compare(native, actual):
    cycle.check(len(native) == len(actual), "Changed head witness length")
    return [dict(tick=tick, differences={key: [first[key], second[key]] for key in cycle.FIELDS
                    if not cycle.runner.filia.equal(first[key], second[key])})
            for tick, (first, second) in enumerate(zip(native, actual, strict=True))
            if any(not cycle.runner.filia.equal(first[key], second[key]) for key in cycle.FIELDS)]


def audit(directory, binary):
    runner = cycle.runner
    report = json.loads((directory / "report.json").read_bytes())
    cycle.check(report["simulator_sha256"] == runner.filia.digest(binary), "Changed simulator binary")
    actual, restored = (cycle.packed(directory / (label+".z")) for label in ("normal", "restored"))
    cases = list(cycle.cases())
    cycle.check(report["inputs_sha256"] == runner.key(cases), "Changed input matrix")
    cycle.check(report["reference_hashes"][Path(cycle.__file__).name] == runner.filia.digest(Path(cycle.__file__)),
                "Changed native head-cycle observer")
    cycle.check([case["id"] for case in cases] == [result["id"] for result in report["results"]],
                "Changed reported case order")
    field_counts, results = Counter(), []
    for case, result in zip(cases, report["results"], strict=True):
        path = Path(result["reference_file"])
        cycle.check(result["reference_sha256"] == runner.filia.digest(path), "Changed original head bank")
        native = cycle.packed(path)["witness"]
        observed = actual[case["id"]]
        raw = compare(native, observed)
        first = cycle.difference(native, observed)
        rollback = observed != restored[case["id"]]
        cycle.check(first == result["first"] and rollback == result["rollback"], "Changed raw comparison")
        for row in raw:
            field_counts.update(row["differences"].keys())
        results.append(dict(id=case["id"], checked=len(native), raw=raw,
                            noninitial_mismatches=sum(row["tick"] != 0 for row in raw),
                            native_outcome=cycle.outcome(case, native),
                            host_outcome=cycle.outcome(case, observed), rollback=rollback,
                            reference_file=result["reference_file"], reference_sha256=result["reference_sha256"]))
    return dict(audit_source_sha256=runner.filia.digest(Path(__file__)),
                report_sha256=runner.filia.digest(directory / "report.json"),
                normal_sha256=runner.filia.digest(directory / "normal.z"),
                restored_sha256=runner.filia.digest(directory / "restored.z"),
                simulator_sha256=report["simulator_sha256"], reference_key=report["reference_key"],
                inputs_sha256=report["inputs_sha256"], cases=len(cases),
                checked=sum(row["checked"] for row in results),
                raw_matching_cases=sum(not row["raw"] for row in results),
                noninitial_matching_cases=sum(not row["noninitial_mismatches"] for row in results),
                raw_mismatch_ticks=sum(len(row["raw"]) for row in results),
                noninitial_mismatch_ticks=sum(row["noninitial_mismatches"] for row in results),
                field_counts=field_counts, rollback_differences=sum(row["rollback"] for row in results),
                native_outcome_errors=sum(row["native_outcome"] is not None for row in results),
                host_outcome_errors=sum(row["host_outcome"] is not None for row in results), results=results)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--run", type=Path, required=True)
    cli.add_argument("--host", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--verify-only", action="store_true")
    args = cli.parse_args()
    report = audit(args.run, args.host)
    if args.verify_only:
        cycle.check(json.loads(args.out.read_bytes()) == report, "Changed full head audit")
    else:
        cycle.runner.save(args.out, cycle.runner.encode(report))
    print(json.dumps({key: value for key, value in report.items() if key != "results"}, sort_keys=True))


if __name__ == "__main__":
    main()
