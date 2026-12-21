"""Verify original child captures from the saved comparison. Keep host differences visible."""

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
class Grab:
    child: int
    first: int
    release: int
    records: tuple
    damage: tuple


STUN = {"parasoul": 369, "umbrella": 402, "squigly": 437, "fukua": 340, "eliza": 458, "filia": 336}
GROUPS = {
    "parasoul": ("s-soldiercall-point.special", "s-soldiercall-point.release"),
    "umbrella": ("forward-grab.throw", "back-grab.throw", "air-grab.throw", "wishmaker-late.release"),
    "squigly": ("whipstance-m.special", "whipstance-m.release"),
    "fukua": ("s-shadowclone-m.special", "s-shadowclone-m.release"),
    "eliza": ("s-servantsummon-h.special", "s-servantsummon-h.release"),
}


def observed(slug, name, mirror, release_stop=False):
    """Zero-based x86 ticks, relative Throw_Stun records, and absolute hit and HP events."""
    late = name.endswith(".release")
    shift = 90 if late else 0
    if slug == "parasoul":
        first, end = ((197, 229) if mirror else (196, 230)) if late else (111, 135)
        records = ((0, 33), (5, 18), (10, 39), (13, 40), (16, 41), (19, 42), (22, 39))
        if late:
            records += ((25, 40), (28, 41), (31, 42), (end - first, 39))
        return Grab(45, first, end, records, ((first, 1, 15300), (end, 2, 15000)))
    if slug == "umbrella":
        if name == "wishmaker-late.release":
            return Grab(69, 182, 280, ((0, 45), (98, 2)), ((181, 1, 15500), (182, 2, 15500)))
        # The point now consumes the first freeze tick during unlink.
        # The bubble's independent release clock retains its old deadline.
        if name == "air-grab.throw":
            first = 75 if release_stop else 76
            return Grab(64, first, 198, ((0, 45), (198-first, 2)), ((19, 1, 15500), (35, 1, 15000)))
        first = 79 if release_stop else 80
        return Grab(64, first, 178, ((0, 45), (178-first, 2)), ((43, 1, 14700),))
    if slug == "fukua":
        first = 54 + shift
        return Grab(10, first, first + 26, ((0, 0), (14, 20), (17, 0), (24, 11), (26, 6)),
                    ((first, 1, 15500), (first + 26, 2, 14750)))
    if slug == "squigly":
        first = (44 if mirror else 42) + shift
        duration = 44 if mirror else 42
        return Grab(51, first, first + duration, ((0, 1), (18, 31), (duration, 1)), ((first, 1, 14900),))
    if slug == "eliza":
        first = 43 + shift
        return Grab(35, first, first + 28, ((0, 2), (16, 20), (21, 31), (25, 30), (28, 18)),
                    ((first, 1, 15500),))
    raise ValueError(slug)


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def uses_release_stop(report, slug):
    revision = report["reference_hashes"].get("roster_release_stop.py")
    if revision is None:
        return False
    require(slug == "umbrella" and revision == runner.filia.digest(Path(runner.roster_release_stop.__file__)),
            "unknown release clock revision")
    return True


def check(case, rows, grab):
    actor, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    stun = STUN[case["opponent"]]
    events = []
    prior = (0, 15500)
    for i, f in enumerate(rows):
        require(f["tick"] == i, f"missing tick {i}")
        require(not any(f[k] for k in ("blocked", "p2_blocked", victim + "hits", victim + "holding")),
                f"unexpected counter-grab, strike or block at {i}")
        pair = f[actor + "hits"], f[victim + "life"]
        if pair != prior:
            events.append((i, *pair))
            prior = pair
        if grab.first <= i <= grab.release:
            record = next(r for offset, r in reversed(grab.records) if i >= grab.first + offset)
            require((f[victim + "move"], f[victim + "record"]) == (stun, record)
                    and f[victim + "pose"] > 1 and not f[actor + "holding"],
                    f"expected child attachment with move {stun}, record {record} at {i}")
    require(tuple(events) == grab.damage, f"unexpected hit and life sequence {events}")
    if grab.child == 64:
        # The point releases first. Its last selected record remains visible
        # while the opponent pauses, before the child selects record 45.
        release = 72 if grab.release == 198 else 76
        require(rows[release - 1][actor + "holding"] == 1,
                "bubble did not follow the point throw")
        for i in range(release, grab.first):
            f = rows[i]
            require((f[actor + "holding"], f[victim + "move"], f[victim + "record"]) == (0, stun, 20),
                    f"incorrect point release before bubble at {i}")
            require(f[victim + "stop"] == grab.first - i - 1, f"incorrect release stop at {i}")
    else:
        require(rows[grab.first - 1][victim + "move"] != stun, "victim already in throw stun before child contact")
    if grab.release < len(rows):
        require(grab.release + 3 < len(rows) and rows[grab.release + 3][victim + "move"] != stun,
                "recipient did not exit throw stun")
    else:
        require(grab.child == 64, "missing release")
    if grab.child == 51:
        first = rows[grab.first][victim + "x"]
        turn = rows[grab.first + 18][victim + "x"]
        last = rows[grab.release][victim + "x"]
        sign = 1 if case["facing_right"] == (case["player"] == 1) else -1
        offsets = (49.5, -567.5) if case["opponent"] == "squigly" else (45.5, -511.5)
        require(((turn - first) * sign, (last - first) * sign) == offsets,
                "incorrect recipient displacement on the Squigly carrier")


def replay(case, grab, cached, oracle):
    """Optional independent x86 pass. Extend only the bubble windows that end before release."""
    from roster_spawn_scene import _read
    extra = 145 if grab.child == 64 else 0
    trial = dict(case, frames=case["frames"] + [[0, 0]] * extra)
    rows = []
    for f in oracle.run_case(trial):
        i = len(rows)
        rows.append(f)
        manager = next(m for m in oracle.spawn_scene if m.side == case["player"] - 1)
        link = getattr(manager, "linked", None)
        if i < grab.first:
            require(link is None, f"early child capture at {i}")
            continue
        require(link and link.owner.child == grab.child, f"wrong child at {i}")
        helper, target = link.owner, link.target
        attached = i < grab.release
        expected = (target.actor, helper.actor) if attached else (0, 0)
        require(bool(helper.holding) == attached and
                (_read(helper, 0x338), _read(target, 0x334)) == expected,
                f"inconsistent attachment links at {i}")
    require(len(rows) == len(trial["frames"]) and rows[:len(cached)] == cached,
            "new original does not reproduce the entire cached input")
    check(case, rows, grab)
    return extra


def audit(args):
    counts = Counter()
    ticks = extra = 0
    if args.live:
        runner.init_oracle(args.exe, args.build / ("skullgirls-foit-dump" + runner.EXT), args.data, args.modules, True)
    for slug in args.character or GROUPS:
        cases = list(map(json.loads, (args.reports / slug / "inputs.jsonl").read_bytes().splitlines()))
        report = read_report(args.reports, slug, cases)
        require(report and runner.key(report["reference_hashes"]) == report["reference_key"],
                f"missing or inconsistent reference hashes for {slug}")
        release_stop = uses_release_stop(report, slug)
        if args.live:
            oracle = runner.oracle
            if slug == "umbrella" and not release_stop:
                # A historical replay must use the same sample-only
                # release code as the original spawn survey.
                from roster_fast import FastRosterReference
                oracle = FastRosterReference(args.exe, args.build / ("skullgirls-foit-dump" + runner.EXT),
                                             args.data, args.modules)
                runner.configure(oracle)
                runner.extensions.configure(oracle)
                runner.spawns.configure(oracle)
        required = set(product(GROUPS[slug], (slug, "filia"), (1, 2), (False, True)))
        for c, result in zip(cases, report["results"], strict=True):
            name = ".".join(c["id"].split(".")[3:-1])
            if name not in GROUPS[slug]:
                continue
            key = (name, c["opponent"], c["player"], c["facing_right"])
            require(key in required, f"duplicate or unexpected configuration {c['id']}")
            required.remove(key)
            grab = observed(slug, name, c["opponent"] == slug, release_stop)
            try:
                errors = []
                rows = original(args.cache, c, result, errors)
                require(not errors, ", ".join(errors))
                require(len(rows) == len(c["frames"]) and result["status"] in ("different", "matched")
                        and not runner.outcome(c, rows), "partial original or missing intended outcome")
                check(c, rows, grab)
                if args.live:
                    extra += replay(c, grab, rows, oracle)
            except (AssertionError, IndexError) as exc:
                raise AssertionError(f"{c['id']} {exc}") from exc
            counts[result["status"]] += 1
            ticks += len(rows)
        require(not required, f"missing configurations {sorted(required)}")
    print(f"{sum(counts.values())} original child captures across {ticks:,} ticks. "
          f"Host results were {counts['matched']} matched and {counts['different']} different.")
    if args.live:
        print(f"Fresh x86 pointer checks included {extra:,} additional neutral ticks outside the host comparison.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, default=runner.ROOT / "build/roster-spawns")
    parser.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    parser.add_argument("--character", choices=tuple(GROUPS), action="append")
    parser.add_argument("--live", action="store_true", help="Recheck pointers and extend the short bubble inputs")
    parser.add_argument("--exe", type=Path, default=runner.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--build", type=Path, default=runner.ROOT / "build/roster-w24")
    parser.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=runner.ROOT / "output/native-compare-deps")
    audit(parser.parse_args())
