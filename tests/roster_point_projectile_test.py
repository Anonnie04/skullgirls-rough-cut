"""Audit the independent Peacock and Eliza projectile extensions."""
from __future__ import annotations

import argparse
from collections import Counter
import importlib
import itertools
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_point_projectile as adapter
import roster_point_extensions as nose
from roster_status import read_report

runner = importlib.import_module("compare-roster")
MOVES = dict(l=190, m=194, h=198)
# Each sequence reached the second summon before the original fixture stop.
# The following kick was intentionally sampled at the end of the second move.
NEXT = dict(l=122, m=124, h=126)
# stop, follow-up command tick, second impact against mirror / Filia, final life
MEASURED = {"l-m": (73, 57, 80, 76, 14300), "l-h": (73, 54, 84, 82, 14400),
            "m-l": (66, 57, 98, 104, 14300), "m-h": (76, 57, 86, 87, 14300),
            "h-l": (66, 57, 101, 109, 14400), "h-m": (76, 60, 79, 79, 14300)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def collect(folder, slug="peacock"):
    cases = list(map(json.loads, (folder / slug / "inputs.jsonl").read_bytes().splitlines()))
    runner.validate(cases)
    report = read_report(folder, slug, cases)
    if not report:
        raise ValueError(f"{folder}: missing {slug} report")
    selected = ".first-summon-" if slug == "peacock" else ".first-c-mp-2nd."
    rows = {case["id"]: (case, result) for case, result in zip(cases, report["results"], strict=True)
            if selected in case["id"]}
    require(len(rows) == (48 if slug == "peacock" else 8), "incomplete supplemental matrix")
    return report, rows


def check_path(case, frames, order, opponent, player, right):
    ident = case["id"]
    point, victim = ("", "p2_") if player == 1 else ("p2_", "")
    start, follow = order.split("-")
    _, kick, mirror_tick, filia_tick, life = MEASURED[order]
    require((case["opponent"], case["player"], case["facing_right"]) == (opponent, player, right), ident)
    require((case["source_move"], case["expected_move"]) == (MOVES[start], MOVES[follow]), ident)
    for tick, move in ((6, MOVES[start]), (18 if start == "l" else 21, MOVES[follow]), (kick, NEXT[follow])):
        require(frames[tick][point + "move"] == move, f"{ident}: expected {move} at {tick}")
    filia = opponent == "filia"
    first = {"m": 64 if filia else 63, "h": 70,
             "l": (74 if right == (player == 1) else 73) if filia else 60-player}[start]
    second = filia_tick if filia else mirror_tick
    partial = 14850 if start == "m" else 14950
    for tick, row in enumerate(frames):
        hits = int(tick >= first) + int(tick >= second)
        require(row[point + "hits"] == hits and row[point + "blocked"] == 0 and
                row[victim + "life"] == (15500, partial, life)[hits] and row[victim + "hits"] == 0,
                f"{ident}: unexpected contact at tick {tick}")


def check_dependencies(old, new, extension):
    hashes = dict(new["reference_hashes"])
    path = Path(extension.__file__)
    require(hashes.pop(path.name, None) == runner.filia.digest(path), "missing or stale native adapter")
    require(hashes == old["reference_hashes"], "unrelated native dependency changed")
    for report in (old, new):
        require(runner.key(report["reference_hashes"]) == report["reference_key"], "invalid reference identity")


def audit_eliza(before, after, cache, require_match):
    old, prior = collect(before, "eliza")
    new, latest = collect(after, "eliza")
    check_dependencies(old, new, nose)
    counts = Counter()
    for opponent, player, right in itertools.product(("eliza", "filia"), (1, 2), (True, False)):
        ident = f"eliza.vs-{opponent}.p{player}.first-c-mp-2nd.contact.{'r' if right else 'l'}"
        before_case, first = prior[ident]
        case, result = latest[ident]
        require(before_case == case and len(case["frames"]) == 154, f"{ident}: changed input")
        require((case["opponent"], case["player"], case["facing_right"]) == (opponent, player, right), ident)
        for report, row in ((old, first), (new, result)):
            require(row["reference_bank"] == report["reference_key"], f"{ident}: inconsistent bank")
        key = runner.key(case) + ".z"
        prefix, reason = runner.read_trace(cache / first["reference_bank"] / key)
        rows, stop = runner.read_trace(cache / result["reference_bank"] / key)
        require(len(prefix) == first["checked"] == 37 and reason == first["reason"] and
                reason == "tick 37, eliza child 20 in move 139" and nose.affects(case, prefix, reason),
                f"{ident}: unexpected old stop")
        require(not stop and len(rows) == result["checked"] == 154 and rows[:37] == prefix and
                not nose.affects(case, rows, stop), f"{ident}: changed prefix or incomplete reference")
        require(runner.outcome(case, rows) is None and not result.get("rollback") and
                result["status"] in ("matched", "different"), f"{ident}: invalid replay")
        if require_match:
            require(result["status"] == "matched", f"{ident}: unresolved gameplay difference")
        point, victim = ("", "p2_") if player == 1 else ("p2_", "")
        require(rows[37][point + "move"] == 139, f"{ident}: missing c.MP follow-up")
        for tick, frame in enumerate(rows):
            hits = int(tick >= 15) + int(tick >= 37)
            require(frame[point + "hits"] == hits and frame[point + "blocked"] == 0 and
                    frame[victim + "life"] == (15500, 14950, 14650)[hits] and frame[victim + "hits"] == 0,
                    f"{ident}: unexpected contact at tick {tick}")
        counts.update({result["status"]: 1, "prior": 37, "extended": len(rows)})
    return counts


def audit(before, after, cache, require_match):
    old, prior = collect(before)
    new, latest = collect(after)
    check_dependencies(old, new, adapter)
    counts = Counter()
    for order, opponent, player, right in itertools.product(MEASURED, ("peacock", "filia"), (1, 2), (True, False)):
        ident = f"peacock.vs-{opponent}.p{player}.first-summon-{order}.projectile.{'r' if right else 'l'}"
        before_case, first = prior[ident]
        case, result = latest[ident]
        require(case == before_case and len(case["frames"]) == 277, f"{ident}: changed stream")
        key = runner.key(case) + ".z"
        for report, row in ((old, first), (new, result)):
            require(row["reference_bank"] == report["reference_key"], f"{ident}: inconsistent bank")
        prefix, reason = runner.read_trace(cache / first["reference_bank"] / key)
        frames, stop = runner.read_trace(cache / result["reference_bank"] / key)
        old_tick = MEASURED[order][0]
        require(len(prefix) == old_tick == first["checked"] and reason == first["reason"] and
                reason == f"tick {old_tick}, concurrent point and projectile attack" and
                adapter.affects(case, prefix, reason), f"{ident}: unexpected old stop")
        require(len(frames) == result["checked"] == 277 and not stop and not result["reason"] and
                not adapter.affects(case, frames, stop), f"{ident}: incomplete extension")
        require(frames[:old_tick] == prefix, f"{ident}: changed original prefix")
        require(runner.outcome(case, frames) is None, f"{ident}: missing ordered summons")
        require(result["status"] in ("matched", "different") and not result.get("rollback"),
                f"{ident}: unexpected grade or restoration failure")
        if require_match:
            require(result["status"] == "matched", f"{ident}: unresolved gameplay difference")
        check_path(case, frames, order, opponent, player, right)
        counts.update({result["status"]: 1, "prior": old_tick, "extended": len(frames)})
    return counts


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for argument in ("before", "after", "cache"):
        cli.add_argument("--" + argument, type=Path, required=True)
    cli.add_argument("--require-match", action="store_true", help="Require the new host to match each full trace")
    cli.add_argument("--include-eliza", action="store_true", help="Also verify all eight c.MP follow-ups")
    args = cli.parse_args()
    print("Peacock extended native comparison", dict(audit(args.before, args.after, args.cache, args.require_match)))
    if args.include_eliza:
        print("Eliza extended native comparison", dict(audit_eliza(args.before, args.after, args.cache, args.require_match)))
