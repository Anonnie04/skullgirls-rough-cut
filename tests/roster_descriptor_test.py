"""Check descriptor consumption across move links, then grade the complete paired inputs."""

import argparse
from collections import Counter
from dataclasses import dataclass
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_reference_delta import original, runner
from roster_status import read_report


@dataclass(frozen=True)
class Probe:
    tick: int
    move: int
    record: int
    contacts: tuple
    source_stop: int
    victim_stop: int
    damage: int

    @property
    def fresh(self):
        return self.tick == self.contacts[-1]

    @property
    def window(self):
        end = max(self.tick + 1, self.contacts[-1] + max(self.source_stop, self.victim_stop))
        return range(self.contacts[0] - 1, end + 1)


# Measured x86 contacts. The disputed records in the first two rows
# carry a spent descriptor. The last two install a third attack.
GROUPS = {
    "annie": ("j-hk.block",),
    "cerebella": ("j-d-mp.close", "j-d-mp-ready-hit.contact"),
    "msfortune": ("s-bbx.super", "s-bbx-min.meter"),
    "umbrella": ("j-hp.close", "j-hp.block"),
}
CEREBELLA_MIRROR = ("j-d-mp.block", "j-d-mp-ready-block.contact")


def probe(slug, name):
    block = "block" in name
    if slug == "annie":
        return Probe(47, 150, 1, (30,), 9, 9, 0)
    if slug == "cerebella":
        return Probe(42, 122, 1, (23,), 12, 12 if block else 21, 0 if block else 800)
    if slug == "msfortune":
        return Probe(101, 206, 1, (89, 95, 101), 0, 0, 350)
    if slug == "umbrella":
        return Probe(50, 172, 3, (34, 42, 50), 3, 3, 0 if block else 150)
    raise ValueError(slug)


def require(value, message):
    if not value:
        raise AssertionError(message)


def validate(case, rows, spec):
    key = case["id"]
    source, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    tick = spec.tick
    require(len(rows) > spec.window[-1], f"{key} truncated descriptor window")
    before, current = rows[tick - 1], rows[tick]
    require((before[source + "active"], current[source + "active"], current[source + "eligible"],
             current[source + "move"], current[source + "record"]) ==
            (int(not spec.fresh), 1, int(spec.fresh), spec.move, spec.record),
            f"{key} unexpected descriptor at tick {tick}")
    for i in spec.window:
        row = rows[i]
        count = sum(t <= i for t in spec.contacts)
        since = i - spec.contacts[count - 1] if count else None
        hits, blocks = (count, 0) if spec.damage else (0, count)
        require((row[source + "hits"], row[source + "blocked"], row[victim + "life"]) ==
                (hits, blocks, 15500 - count * spec.damage), f"{key} incorrect contact at tick {i}")
        for side, duration in ((source, spec.source_stop), (victim, spec.victim_stop)):
            stop = max(0, duration - since) if count else 0
            require(row[side + "stop"] == stop, f"{key} incorrect {side}stop at tick {i}")


def fixtures(args):
    for slug, names in GROUPS.items():
        cases = list(map(json.loads, (args.reports / slug / "inputs.jsonl").read_bytes().splitlines()))
        report = read_report(args.reports, slug, cases)
        require(report and runner.key(report["reference_hashes"]) == report["reference_key"],
                f"invalid original reference for {slug}")
        pending = set(product(names, (slug, "filia"), (1, 2), (False, True)))
        if slug == "cerebella":
            pending.update(product(CEREBELLA_MIRROR, (slug,), (1, 2), (False, True)))
        for case, saved in zip(cases, report["results"], strict=True):
            name = ".".join(case["id"].split(".")[3:-1])
            trial = name, case["opponent"], case["player"], case["facing_right"]
            if trial not in pending:
                continue
            pending.remove(trial)
            errors = []
            expected = original(args.cache, case, saved, errors)
            require(not errors and len(expected) == len(case["frames"]), f"{case['id']} {errors}")
            spec = probe(slug, name)
            validate(case, expected, spec)
            yield case, expected, spec
        require(not pending, f"{slug} missing inputs {sorted(pending)}")


def run(args):
    probes = list(fixtures(args))
    cases = [case for case, _, _ in probes]
    binary = args.build.resolve() / "filia-trace.exe"
    digest = runner.filia.digest(binary)
    host = runner.host(binary, args.data.resolve(), cases, False)
    restored = runner.host(binary, args.data.resolve(), cases, True)
    require(digest == runner.filia.digest(binary), "simulator changed during replay")
    results = []
    for case, expected, spec in probes:
        key = case["id"]
        rows = host[key]
        # Check the full input without changing the comparator or truncating
        # a later difference. A missing scenario outcome remains unreached.
        result = runner.compare(case, rows, restored[key], expected, None)
        changed = [i for i in spec.window if any(
            not runner.filia.equal(value, rows[i][field]) for field, value in expected[i].items())]
        result.update(descriptor_tick=spec.tick, fresh=spec.fresh, window_frames=len(spec.window),
                      window_errors=changed)
        if changed or result["status"] != "matched":
            first = result.get("first") or result.get("rollback") or {}
            print(key, "descriptor differences", changed, "full", result["status"],
                  first.get("tick"), first.get("differences") or result.get("outcome_error"))
        results.append(result)

    summary = dict(simulator_sha256=digest, cases=len(results),
                   window_frames=sum(r["window_frames"] for r in results),
                   window_failures=sum(bool(r["window_errors"]) for r in results),
                   checked=sum(r["checked"] for r in results),
                   counts=dict(Counter(r["status"] for r in results)),
                   rollback_differences=sum("rollback" in r for r in results))
    print(summary)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(dict(summary, results=results), indent=2), encoding="utf-8")
    return int(bool(summary["window_failures"] or summary["rollback_differences"] or
                    (args.require_full and summary["counts"].get("matched") != len(results))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    parser.add_argument("--reports", type=Path, default=runner.ROOT / "build/roster-full31")
    parser.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--require-full", action="store_true", help="Also require every complete input to match")
    raise SystemExit(run(parser.parse_args()))
