"""Regression check for Peacock's measured projectile reactions. Uses cached x86 traces only."""

import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from roster_status import read_report

runner = importlib.import_module("compare-roster")

# The crouching or airborne target in an ordinary close j.MK attempt can
# miss the projectile. Only the descent hit requests prove these reactions.
# The count includes earlier point strikes in a string, so a passing first
# strike cannot conceal a missing projectile follow-up.
GROUPS = {
    "s-bangbullet.special": 1,
    "s-bangbullet.release": 2,
    "bang-triple.projectile": 3,
    "s-hp.close": 2,
    "s-mp-to-s-hp.cancel": 3,
    **{f"j-mk-{d}-descent-hit.contact": 1 for d in ("f", "n", "b")},
    **{f"s-littleboy-{k}.{mode}": 1 for k in "lmh" for mode in ("special", "release")},
    "s-itemdrop-h.special": 1,
    "s-itemdrop-h.release": 2,
    "s-itemdrop-h-hold-72.projectile": 1,
    "s-itemdrop-h-hold-185.projectile": 1,
    "s-itemdrop-m-hold-185.projectile": 1,
    "j-hk.close": 3,
}
OBSERVED = ("move", "record", "pose", "ticks_left", "life", "stop", "x", "y", "vx", "vy", "facing")


def group(case):
    return ".".join(case["id"].split(".")[3:-1])


def require(value, message):
    if not value:
        raise AssertionError(message)


def inspect(case, frames):
    """Validate the original first, even for generator intents that only request move entry."""
    name = group(case)
    a, b = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    air = name == "j-hk.close"
    require(len(frames) == len(case["frames"]), "truncated original")
    failure = runner.outcome(case, frames)
    require(not failure, failure)
    require(not any(f[a + "blocked"] or f[b + "blocked"] or f[b + "hits"] or
                    f[a + "holding"] or f[b + "holding"] for f in frames), "unexpected block, capture or return hit")
    impacts = [i for i in range(1, len(frames)) if frames[i][a + "hits"] > frames[i-1][a + "hits"]]
    damage = [i for i in range(1, len(frames)) if frames[i][b + "life"] < frames[i-1][b + "life"]]
    require(impacts == damage and len(impacts) == frames[-1][a + "hits"] == GROUPS[name],
            f"expected {GROUPS[name]} damaging contacts, got hits {impacts}, damage {damage}")
    require(any(f[a + "move"] == case["expected_move"] for f in frames[:impacts[-1]+1]),
            "last contact precedes requested move")
    events = []
    for number, tick in enumerate(impacts, 1):
        hit = frames[tick]
        stop = hit[b + "stop"]
        live = tick + stop + 1
        require(stop > 0 and live + 1 < len(frames), f"missing freeze or recovery at {tick}")
        require(hit[a + "hits"] == number and hit[b + "move"] >= 0 and hit[b + "record"] >= 0,
                f"missing hit or original record at {tick}")
        require((hit[b + "y"] > 0 if air else hit[b + "y"] == hit[b + "vy"] == 0),
                f"wrong victim stance at {tick}")
        for i in range(tick, live):
            require(frames[i][b + "stop"] == stop - (i - tick), f"victim freeze clock at {i}")
            require(all(frames[i][b + key] == hit[b + key] for key in OBSERVED if key != "stop"),
                    f"victim changed during freeze at {i}")
        require(frames[live][b + "stop"] == 0, f"victim still frozen at {live}")
        changed = next((i for i in range(live, len(frames)) if frames[i][b + "move"] != hit[b + "move"]), None)
        require(changed is not None and changed == live + hit[b + "ticks_left"],
                f"first reaction expired at {changed}, expected {live + hit[b + 'ticks_left']}")
        if number < len(impacts):
            require(changed < impacts[number], f"original did not resume before hit {number + 1}")
        require(frames[live][b + "x"] != hit[b + "x"] or frames[live][b + "y"] != hit[b + "y"],
                f"no original movement after freeze at {live}")
        events.append(dict(tick=tick, damage=frames[tick-1][b + "life"] - hit[b + "life"],
                           resumed=live, next_move_tick=changed))
    return events


def sample(case, frames, events):
    attacker, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    selected = {i for event in events for i in (event["tick"], event["resumed"] - 1,
                                                event["resumed"], event["next_move_tick"])}
    return [dict(tick=i, hits=frames[i][attacker + "hits"], owner_stop=frames[i][attacker + "stop"],
                 victim={k: frames[i][victim + k] for k in OBSERVED}) for i in sorted(selected)]


def select(folder, names):
    path = folder / "peacock"
    inputs = list(map(json.loads, (path / "inputs.jsonl").read_bytes().splitlines()))
    # The medium drop held for 185 ticks hits the mirror on tick 204.
    # The four Filia inputs only enter the move. They provide no evidence
    # about the victim's reaction and stay in the ordinary combat inventory.
    def opponents(name):
        return ("peacock",) if name == "s-itemdrop-m-hold-185.projectile" else ("peacock", "filia")

    selected = [c for c in inputs if group(c) in names and c["opponent"] in opponents(group(c))]
    runner.validate(selected)
    expected = {(n, o, p, f) for n in names for o in opponents(n) for p in (1, 2) for f in (True, False)}
    actual = {(group(c), c["opponent"], c["player"], c["facing_right"]) for c in selected}
    require(actual == expected and len(selected) == len(expected),
            f"missing or duplicated inputs {sorted(expected - actual)}")
    if (path / "report.json").is_file():
        report = read_report(folder, "peacock", inputs)
        return selected, report, report["reference_key"]
    progress = json.loads((path / "progress.json").read_bytes())
    return selected, progress, progress["original"]


def run(args):
    selected, report, bank = select(args.reports, set(args.case or GROUPS))
    by_id = {r["id"]: r for r in report["results"]}
    simulator = report["simulator_sha256"]
    if args.build:
        binary = args.build / ("filia-trace" + runner.EXT)
        simulator = runner.filia.digest(binary)
        host = runner.host(binary, args.data, selected, False)
        restored = runner.host(binary, args.data, selected, True)
        require(simulator == runner.filia.digest(binary), "binary changed during replay")
    results = []
    for case in selected:
        ident = case["id"]
        old = by_id.get(ident)
        key = old["reference_bank"] if old else bank
        path = args.cache / key / (runner.key(case) + ".z")
        row = dict(id=ident, reference_bank=key, status="unsupported", checked=0)
        if not path.is_file() or not args.build and not old:
            row["reason"] = "missing cached original or comparison result"
        else:
            frames, reason = runner.read_trace(path)
            if args.build:
                row.update(runner.compare(case, host[ident], restored[ident], frames, reason))
            else:
                row.update(old)
            try:
                require(not reason, reason)
                require(row["checked"] == len(frames), "recorded frame count changed")
                events = inspect(case, frames)
                row.update(contacts=events, original_evidence=sample(case, frames, events))
                if args.build:
                    row["host_evidence"] = sample(case, host[ident], events)
            except AssertionError as exc:
                row["evidence_error"] = str(exc)
                if row["status"] == "matched":
                    row["status"] = "unreached"
        results.append(row)
    counts = Counter(row["status"] for row in results)
    summary = dict(simulator_sha256=simulator, reference_key=bank, host_replayed=bool(args.build),
                   cases=len(results), checked=sum(row["checked"] for row in results), counts=counts,
                   verified_contacts=sum(len(row.get("contacts", [])) for row in results),
                   rollback_differences=sum("rollback" in row for row in results))
    runner.save(args.out, json.dumps(dict(summary, results=results), indent=2, allow_nan=False).encode())
    print(summary)
    for name in sorted(set(map(group, selected))):
        rows = [row for row in results if group(row) == name]
        bad = next((row for row in rows if row["status"] != "matched"), None)
        if bad:
            failure = bad.get("first") or bad.get("rollback")
            why = (f"tick {failure['tick']} {sorted(failure['differences'])}" if failure
                   else bad.get("evidence_error") or bad.get("reason") or bad.get("outcome_error"))
            print(bad["id"], dict(Counter(row["status"] for row in rows)), why)
    return 1 if counts["different"] or counts["error"] else 0 if counts["matched"] == len(results) else 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=runner.ROOT / "build/roster-full24")
    parser.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    parser.add_argument("--build", type=Path, help="Replay the selected host and rollback, otherwise audit saved results")
    parser.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    parser.add_argument("--out", type=Path, default=runner.ROOT / "build/peacock-impacts.json")
    parser.add_argument("--case", choices=sorted(GROUPS), action="append")
    options = parser.parse_args()
    options.out.parent.mkdir(parents=True, exist_ok=True)
    sys.exit(run(options))
