"""Measure both team balances on previously exercised throws, starting from zero."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re

from roster_inventory import CHARACTERS, DEFAULT_DATA, ROOT
import roster_native
from roster_reserve_tools import runner


def holding(case, frames):
    prefix = "" if case["player"] == 1 else "p2_"
    return [i for i, row in enumerate(frames) if row[prefix + "holding"]]


def prefix_of(short, full):
    # Compare every setup input consumed by RosterReference.run_case.
    setup = ("character", "opponent", "player", "facing_right", "gap", "x", "meter", "requires")
    return (all(short.get(field) == full.get(field) for field in setup)
            and short["frames"] == full["frames"][:len(short["frames"])])


def queue(points, originals, name):
    folder = points / name
    path = folder / "inputs.jsonl"
    report = json.loads((folder / "report.json").read_bytes())
    if report["character"] != name or report["inputs_sha256"] != runner.filia.digest(path):
        raise ValueError(f"Point manifest disagreement for {name}")
    active, misses, skipped, sources = [], [], [], {}
    for c, result in zip(map(json.loads, path.read_bytes().splitlines()), report["results"], strict=True):
        if c["id"] != result["id"] or c["character"] != name:
            raise ValueError(f"Point order disagreement in {name}")
        if c["intent"] != "throw":
            continue
        runner.validate([c])
        k = c["id"]
        if (result["status"] not in ("matched", "unreached") or result.get("reason")
                or result["checked"] != len(c["frames"]) or result.get("differing_fields")
                or "rollback" in result or c.get("requires") or c["meter"] != [500, 500]):
            raise ValueError(f"Incomplete point control {k}")
        bank = result["reference_bank"]
        if not re.fullmatch("[a-f0-9]{64}", bank):
            raise ValueError(f"Invalid original bank for {k}")
        original = originals / bank / (runner.key(c) + ".z")
        rows, reason = runner.read_trace(original)
        if reason or len(rows) != result["checked"] or runner.outcome(c, rows) != result.get("outcome_error"):
            raise ValueError(f"Point outcome disagreement at {k}")
        captured = holding(c, rows)
        sources[k] = dict(status=result["status"], reason=result.get("outcome_error"),
                          reference_bank=bank, reference_sha256=runner.filia.digest(original),
                          input_key=runner.key(c), held_ticks=captured)
        if not captured:
            skipped.append(k)
            continue
        trial = dict(c, meter=[0, 0])
        if result["status"] == "matched":
            active.append(trial)
        else:
            misses.append(trial)
    if len(active) != 24:
        raise ValueError(f"Expected 24 completed throw controls for {name}")
    combinations = Counter((c["opponent"], c["player"], c["facing_right"]) for c in active)
    if len(combinations) != 8 or set(combinations.values()) != {3}:
        raise ValueError(f"Incomplete throw orientations for {name}")
    runner.validate(active + misses)
    aliases = {}
    for short in misses:
        matches = [c for c in active if prefix_of(short, c)]
        if len(matches) != 1:
            raise ValueError(f"Need an independent original for {short['id']}")
        complete = matches[0]
        before = []
        for c in (short, complete):
            source = sources[c["id"]]
            item = originals / source["reference_bank"] / (source["input_key"] + ".z")
            before.append(runner.read_trace(item)[0])
        if before[0] != before[1][:len(before[0])]:
            raise ValueError(f"Original prefix disagrees for {short['id']}")
        aliases[short["id"]] = complete["id"]
    return active, misses, aliases, sources, skipped


def configure(oracle):
    fields = oracle.collision.extra_fields

    def observe(first, second):
        return dict(fields(first, second), meter=first.slot(0x42), p2_meter=second.slot(0x42))

    oracle.collision.extra_fields = observe


def dependencies(args, dump, name):
    sources = runner.dependencies(args, dump, name)
    for module in (__file__, runner.__file__, runner.filia.__file__, roster_native.__file__):
        path = Path(module)
        sources[path.name] = runner.filia.digest(path)
    return sources


def transitions(rows):
    changes = []
    for i, row in enumerate(rows):
        a, b = row["meter"], row["p2_meter"]
        if i == 0 or (a, b) != (rows[i-1]["meter"], rows[i-1]["p2_meter"]):
            changes.append([i, a, b])
    return changes


def evaluate(case, native, reason, host, restore):
    balances = transitions(native)
    if not reason and (len(native) != len(case["frames"]) or balances[0] != [0, 0, 0]):
        raise ValueError(f"Invalid zero-meter measurement at {case['id']}")
    if host is None:
        result = dict(id=case["id"], status="unsupported" if reason else "measured",
                      checked=len(native), reason=reason)
    else:
        result = runner.compare(case, host, restore, native, reason)
        result["host_meter"] = transitions(host)
    result["original_meter"] = balances
    result["held_ticks"] = holding(case, native)
    if not reason and not result["held_ticks"]:
        result["hold_error"] = "No active holder in zero-meter run"
        if result["status"] in ("matched", "measured"):
            result["status"] = "unreached"
    return result


def replay(args, name, dump, binary):
    cases, misses, aliases, baseline, skipped = queue(args.points, args.originals, name)
    hashes = dependencies(args, dump, name)
    bank = args.cache / runner.key(hashes)
    bank.mkdir(exist_ok=True, parents=True)
    trials = cases + misses
    inputs = b"".join(runner.encode(c) + b"\n" for c in trials)
    runner.save(args.out / (name + ".jsonl"), inputs)
    paths = {}
    started = False
    cached = 0
    for c in cases:
        item = bank / (runner.key(c) + ".z")
        if not args.fresh and item.is_file():
            cached += 1
        else:
            if not started:
                runner.init_oracle(args.exe, dump, args.data, args.modules, True)
                configure(runner.oracle)
                started = True
            runner.write_trace(runner.oracle, c, item)
        paths[c["id"]] = item
    measured = {}
    for c in trials:
        k = c["id"]
        path = paths[aliases.get(k, k)]
        original, reason = runner.read_trace(path)
        # An unresolved continuation cannot establish a completed alias.
        if k in aliases:
            original = original[:len(c["frames"])]
        measured[k] = original, reason
    actual = restored = {}
    if binary:
        actual = runner.host(binary, args.data, trials, False)
        restored = runner.host(binary, args.data, trials, True)
    results, diagnostic = [], []
    for c in trials:
        k = c["id"]
        record = evaluate(c, *measured[k], actual.get(k), restored.get(k))
        path = paths[aliases.get(k, k)]
        record["original_file"] = path.name
        record["original_sha256"] = runner.filia.digest(path)
        if k in aliases:
            record["prefix_of"] = aliases[k]
            diagnostic.append(record)
        else:
            results.append(record)
    if hashes != dependencies(args, dump, name):
        raise RuntimeError(f"Original dependencies changed while measuring {name}")
    counts = Counter(q["status"] for q in results)
    failures = sum(bool(q.get("first") or "rollback" in q or q.get("reason") or q.get("hold_error"))
                   for q in diagnostic)
    report = dict(character=name, simulator_sha256=args.simulator, inputs_key=runner.key(trials),
                  point_report_sha256=runner.filia.digest(args.points / name / "report.json"),
                  baseline=baseline, reference_hashes=hashes, reference_key=bank.name,
                  cases=len(results), cached=cached, counts=counts,
                  checked=sum(q["checked"] for q in results),
                  rollback_differences=sum("rollback" in q for q in results + diagnostic),
                  active_misses=diagnostic, diagnostic_failures=failures, no_hold=skipped, results=results)
    suffix = ".json" if binary else ".native.json"
    runner.save(args.out / (name + suffix), (json.dumps(report, indent=2, allow_nan=False) + "\n").encode())
    print(name, dict(counts), report["checked"], "ticks,", cached, "cached,",
          len(diagnostic), "active misses,", failures, "diagnostic failures", flush=True)
    return bool(failures or counts["matched" if binary else "measured"] != len(cases))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--build", type=Path, default=ROOT / "build/parity-release")
    parser.add_argument("--out", type=Path, default=ROOT / "build/roster-capture-meter")
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--points", type=Path, required=True)
    parser.add_argument("--originals", type=Path, default=ROOT / "build/.roster-reference")
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    parser.add_argument("--fresh", action="store_true")
    parser.add_argument("--native-only", action="store_true")
    parser.set_defaults(fast=True)
    args = parser.parse_args()
    # Select the same per-fighter extensions as the point campaign.
    # For example Big Band releases an air throw with selector zero.
    roster_native.install()
    args.out.mkdir(exist_ok=True, parents=True)
    args.cache = args.cache or args.out / ".reference"
    if args.cache.resolve() == args.originals.resolve():
        parser.error("Use a separate cache for zero-meter trials")
    dump = args.build / ("skullgirls-foit-dump" + runner.EXT)
    binary = None if args.native_only else args.build / ("filia-trace" + runner.EXT)
    args.simulator = runner.filia.digest(binary) if binary else None
    failed = False
    for name in args.character or CHARACTERS:
        failed |= replay(args, name, dump, binary)
        if binary and runner.filia.digest(binary) != args.simulator:
            raise RuntimeError("Host binary changed during replay")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
