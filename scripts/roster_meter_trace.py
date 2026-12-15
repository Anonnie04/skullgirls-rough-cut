"""Compare both original meter slots with exact_meter() at super selection."""

import argparse
from collections import Counter
import importlib
import inspect
import json
from pathlib import Path

from roster_inventory import DEFAULT_DATA, ROOT, load_table
from roster_reference import RosterReference
from roster_scenarios import generate_scenarios


runner = importlib.import_module("compare-roster")
CHARACTERS = ("parasoul", "peacock")
METERS = ("meter", "p2_meter")


def configure(oracle):
    runner.configure(oracle)
    fields = oracle.collision.extra_fields

    def observe(first, second):
        # The collision fixture emits this row after both actions and
        # every immediate command rescan for the current simulation tick.
        return dict(fields(first, second), meter=first.slot(0x42), p2_meter=second.slot(0x42))

    oracle.collision.extra_fields = observe


def precontact(case, frames):
    for tick, row in enumerate(frames):
        for prefix in ("", "p2_"):
            if row[prefix + "life"] != 15500 or any(
                    row[prefix + key] for key in ("hits", "blocked", "holding")):
                raise ValueError(f"Contact during {case['id']} at tick {tick}")


def compare(case, original, reason, actual, restored):
    for frames in (original, actual, restored):
        precontact(case, frames)
    if any(not all(k in row for k in METERS) for row in original):
        raise ValueError(f"Missing native meter at {case['id']}")
    result = runner.compare(case, actual, restored, original, reason)
    if original and [original[0][k] for k in METERS] != case["meter"]:
        raise ValueError(f"Unconfirmed starting resources at {case['id']}")
    for name, rows in (("original", original), ("host", actual)):
        result[name + "_meter"] = [[r[k] for k in METERS] for r in rows]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--build", type=Path, default=ROOT / "build/parity-release")
    parser.add_argument("--out", type=Path, default=ROOT / "build/roster-meter-trace")
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    dump = args.build / ("skullgirls-foit-dump" + runner.EXT)
    binary = args.build / ("filia-trace" + runner.EXT)
    simulator = runner.filia.digest(binary)

    def dependencies():
        sources = {}
        for name in CHARACTERS:
            sources.update(runner.dependencies(args, dump, name))
        path = Path(__file__)
        sources[path.name] = runner.filia.digest(path)
        # Changes to host comparison and outcomes require a new host
        # replay, but only the original setup and trace writer produce
        # cached x86 rows. Pin both of those functions separately.
        for function in (runner.configure, runner.write_trace):
            sources[function.__name__] = runner.key(inspect.getsource(function))
        return sources

    comparison = {Path(module.__file__).name: runner.filia.digest(Path(module.__file__))
                  for module in (runner, runner.filia)}
    sources = dependencies()
    bank = args.out / "original" / runner.key(sources)
    bank.mkdir(parents=True, exist_ok=True)
    cases = []
    for name in CHARACTERS:
        table = load_table(name, dump, args.data)
        rows = [c for c in generate_scenarios(table, include_meter_paths=True)
                if c["category"] == "meter-path"]
        for opponent in (name, "filia"):
            for player in (1, 2):
                for right in (True, False):
                    group = [c for c in rows if (c["opponent"], c["player"], c["facing_right"]) ==
                             (opponent, player, right)]
                    if len(group) != 8 or any(len(c["frames"]) != 10 for c in group):
                        raise ValueError(f"Incomplete command selection matrix for {name}")
        cases.extend(rows)
    runner.validate(cases)
    runner.save(args.out / "inputs.jsonl", b"".join(runner.encode(c) + b"\n" for c in cases))
    oracle = None
    cached = 0
    original = {}
    for case in cases:
        path = bank / (runner.key(case) + ".z")
        if args.fresh or not path.is_file():
            if oracle is None:
                oracle = RosterReference(args.exe, dump, args.data, args.modules)
                configure(oracle)
            runner.write_trace(oracle, case, path)
        else:
            cached += 1
        original[case["id"]] = runner.read_trace(path)
    actual = runner.host(binary, args.data, cases, False)
    restored = runner.host(binary, args.data, cases, True)
    if (simulator != runner.filia.digest(binary) or sources != dependencies()
            or any(runner.filia.digest(ROOT / "scripts" / filename) != digest
                   for filename, digest in comparison.items())):
        raise RuntimeError("Meter comparison dependencies changed during replay")
    results = [compare(c, *original[c["id"]], actual[c["id"]], restored[c["id"]]) for c in cases]
    runner.check_controls(cases, results)
    counts = Counter(r["status"] for r in results)
    checks = sum(r["checked"] for r in results)
    report = dict(cases=len(results), counts=counts, frames=sum(len(c["frames"]) for c in cases),
                  checked=checks, meter_samples=2 * checks, cached=cached,
                  rollback_differences=sum("rollback" in r for r in results),
                  reference_key=runner.key(sources), reference_hashes=sources,
                  comparison_hashes=comparison, simulator_sha256=simulator,
                  inputs_key=runner.key(cases), results=results)
    runner.save(args.out / "report.json", (json.dumps(report, indent=2, allow_nan=False) + "\n").encode())
    print(f"{dict(counts)}, {checks} ticks, {2 * checks} meter samples, {cached} cached")
    for result in [r for r in results if r["status"] != "matched"][:4]:
        print(result["id"], result["status"], result.get("first", {}).get("differences", result["reason"]))
    return int(counts["matched"] != len(cases))


if __name__ == "__main__":
    raise SystemExit(main())
