"""Replay the audited helper captures on a host trace binary and check restored play."""

import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path

from roster_spawn_captures_test import (GROUPS, check, observed, original, read_report,
                                        require, runner, uses_release_stop)


def fixtures(args):
    for slug in args.character or GROUPS:
        cases = list(map(json.loads, (args.reports / slug / "inputs.jsonl").read_bytes().splitlines()))
        report = read_report(args.reports, slug, cases)
        require(report and runner.key(report["reference_hashes"]) == report["reference_key"],
                f"invalid reference for {slug}")
        release_stop = uses_release_stop(report, slug)
        required = set(product(GROUPS[slug], (slug, "filia"), (1, 2), (False, True)))
        for case, saved in zip(cases, report["results"], strict=True):
            name = ".".join(case["id"].split(".")[3:-1])
            if name not in GROUPS[slug]:
                continue
            key = name, case["opponent"], case["player"], case["facing_right"]
            require(key in required, f"unexpected or duplicate case {case['id']}")
            required.remove(key)
            errors = []
            expected = original(args.cache, case, saved, errors)
            require(not errors and len(expected) == len(case["frames"]), f"{case['id']} {errors}")
            grab = observed(slug, name, case["opponent"] == slug, release_stop)
            check(case, expected, grab)
            yield case, expected, grab
        require(not required, f"missing inputs for {slug} {sorted(required)}")


def run(args):
    probes = list(fixtures(args))
    inputs = [case for case, _, _ in probes]
    digest = runner.filia.digest(args.binary)
    host = runner.host(args.binary, args.data, inputs, False)
    restored = runner.host(args.binary, args.data, inputs, True)
    require(digest == runner.filia.digest(args.binary), "host changed during replay")
    results = []
    for case, expected, grab in probes:
        key = case["id"]
        rows = host[key]
        result = runner.compare(case, rows, restored[key], expected, None)
        victim = "p2_" if case["player"] == 1 else ""
        # Report cursor errors independently from preceding motion or
        # contact differences. Always grade the entire stream.
        ticks = range(grab.first, min(grab.release + 1, len(rows)))
        result["helper"] = grab.child
        result["hold_frames"] = len(ticks)
        result["cursor_errors"] = [i for i in ticks if any(
            rows[i][victim + field] != expected[i][victim + field]
            for field in ("move", "record", "ticks_left", "pose"))]
        results.append(result)
        if result["status"] != "matched":
            first = result.get("first") or result.get("rollback") or {}
            print(key, first.get("tick"), first.get("differences") or result.get("reason"))
    summary = dict(simulator_sha256=digest, cases=len(results), checked=sum(r["checked"] for r in results),
                   counts=dict(Counter(r["status"] for r in results)),
                   hold_frames=sum(r["hold_frames"] for r in results),
                   cursor_errors=sum(len(r["cursor_errors"]) for r in results),
                   rollback_differences=sum("rollback" in r for r in results))
    print(summary)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(dict(summary, results=results), indent=2), encoding="utf-8")
    return int(summary["counts"].get("matched") != len(results) or summary["cursor_errors"] != 0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    parser.add_argument("--reports", type=Path, default=runner.ROOT / "build/roster-spawns")
    parser.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    parser.add_argument("--character", choices=tuple(GROUPS), action="append")
    parser.add_argument("--out", type=Path)
    raise SystemExit(run(parser.parse_args()))
