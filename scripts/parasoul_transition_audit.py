"""Replay original selectors and distinguish input dispatch from public motion."""
import argparse
from collections import Counter
from copy import copy
from pathlib import Path
import json
import zlib

import roster_recovery
import roster_spawn_contacts
from filia_inventory import B, F, D, U, LP, MP, HP, LK, MK, HK
from parasoul_followups import _trial
from roster_first_pass import save_json, save_rows
from roster_reference import _RosterPoint
from roster_status import gameplay_match, read_report

runner = roster_recovery.runner
ROOT = runner.ROOT


def generate():
    """New branches, both matchups, slots and physical directions."""
    idle = [0] * 4
    for slot, source, target, punch, kick in ((1, 211, 226, MP, MK), (2, 212, 228, HP, HK)):
        keys = idle + [B] * 47 + [D, D | F, F | punch, F | punch | kick]
        yield from _trial(f"snap{slot}-close", source, target, 229, keys, tail=220, category="contact")
    for branch, direction in ((54, U), (55, U | B)):
        yield from _trial(f"launch-{branch}", 130, branch, 64, idle + [D | HP] + [direction] * 35)
    jump = idle + [U] * 4
    yield from _trial("land-c", 382, 399, 399, jump + [B] * 28 + [B | D] * 34,
                      dummy=jump + [0] * 3 + [HP], category="contact", check_source=False)
    yield from _trial("strict", 38, 33, 36, idle + [B, 0, B] + [0] * 5 + [F, 0, F], category="movement")
    for name, branch, displayed, direction in (("f", 34, 36, 0), ("b", 35, 38, B)):
        yield from _trial("lenient-" + name, 112, branch, displayed,
                          idle + [LP, MP | HP | direction], category="movement")
    # A fresh upward edge in ordinary jump tests the installed local 7C guard.
    yield from _trial("double-check", 69, 66, 67, jump + [0] * 6 + [U],
                      category="movement", check_source=False)

    yield from _trial("back-at-start", 112, 163, 165, idle + [B | LP, B | LP | LK], tail=180, category="contact")
    for label, move, buttons in (("crouch", 21, [D] * 15), ("dash", 36, [LP | MP])):
        # Match the existing early face-down roll setup. Continue through
        # the last recovery scan with a fresh direction or button chord.
        keys = [F | LP] + [0] * 39 + buttons
        for case in _trial("postroll-" + label, 276, move, move, keys, tail=100 - len(keys),
                           gap=1300, category="recovery", check_source=False):
            yield dict(case, setup="OTG_Hit_Front_Land", source_move=457)


def host(binary, data, cases, restored):
    prepared = [dict(c, recovery_source=f"{c['player']}:{c['source']}") if "setup" in c else c for c in cases]
    return runner.host(binary, data, prepared, restored)


class _SnapFlame(roster_spawn_contacts._Spawns):
    """Use the existing original flame controller for close point Snap Out."""

    def supports(self, source, hit):
        return (isinstance(source, _RosterPoint) and source.tables.arguments[2] == "parasoul"
                and source.current == 229 and hit["child_on_hit"] == 66)

    def prepare(self, source, target, hit):
        # The existing validator distinguishes the extra Egret predicates by
        # projectile number. This actor is a point. Supply no child number on
        # a private descriptor view, never on a live point or the original bank.
        point = copy(source)
        point.child = None
        emission = super().prepare(point, target, hit)
        emission.source = source
        return emission


def instrument(oracle):
    scene = oracle.collision
    snap = _SnapFlame()
    original = scene._spawn_contacts.prepare

    def prepare(source, target, hit):
        if snap.supports(source, hit):
            return snap.prepare(source, target, hit)
        return original(source, target, hit)

    scene._spawn_contacts.prepare = prepare


def trace(oracle, case):
    """Read the selected move after each native scan, including same-tick markers."""
    scene = oracle.collision
    create = scene.participants
    events, frames, permissions = [], [], set()

    def participants(*args):
        pair = create(*args)
        point = pair[case["player"] - 1]
        if "setup" in case:
            roster_recovery.seed_point(point, case["source"], case["setup"])
        select = point.select

        def record():
            previous = point.current
            rec = select()
            if previous != point.current:
                events.append([len(frames), previous, point.current])
            if 69 <= previous <= 110:
                permissions.add(point.slot(0x7c))
            return rec

        point.select = record
        return pair

    scene.participants = participants
    try:
        frames.extend(oracle.run_case(case))
    finally:
        scene.participants = create
    if len(frames) != len(case["frames"]):
        raise ValueError(case["id"] + " incomplete native replay")
    return frames, events, sorted(permissions)


def samples(group, cases):
    """One existing replay per selected path. Full orientation tests stay in their source reports."""
    for c in cases:
        if c["player"] != 1 or c["opponent"] != "filia" or not c["facing_right"]:
            continue
        label, category = c["id"].split(".")[3:5]
        if (group == "base" and (label in {"rapid-l", "rapid-m", "rapid-h", "walk-back", "walk-forward",
                                           "jump-forward", "jump-back", "crouch"} or
                                 (label == "j-mk" and category == "whiff"))
                or group == "point" and label in {"first-dash-jump", "first-pushblock-c", "first-pushblock-s"}
                or group == "followups" and (label in {"first-air-guard", "first-air-push-t25", "first-launch-sj",
                                                       "first-kara-air", "first-kara-back"} or
                                             label.startswith(("first-toss-", "first-bounce-")) and
                                             not label.startswith("first-bounce-t"))
                or group == "recovery" and (label.startswith("roll-") or label.startswith("burst-")
                                            and label.endswith("-punch"))):
            yield c


def replay(args):
    if (args.out / "report.json").exists():
        raise ValueError("Choose a fresh output directory to preserve the prior build")
    binary = args.build / "filia-trace.exe"
    digest = runner.filia.digest(binary)
    cases = list(generate())
    runner.validate(cases)
    save_rows(args.out / "inputs.jsonl", cases)
    actual = host(binary, args.data, cases, False)
    restored = host(binary, args.data, cases, True)
    runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
    instrument(runner.oracle)
    (args.out / "native").mkdir(parents=True, exist_ok=True)
    trial = []
    for c in cases:
        frames, events, jumps = trace(runner.oracle, c)
        result = runner.compare(c, actual[c["id"]], restored[c["id"]], frames, None)
        result.update(select=events, jump_slots=jumps, native=runner.key(frames))
        runner.save(args.out / "native" / (runner.key(c) + ".z"), zlib.compress(runner.encode([frames, None])))
        trial.append(result)
        if not gameplay_match(result):
            print(c["id"], result.get("first"), flush=True)
        if len(trial) % 8 == 0:
            print(len(trial), Counter(r["status"] for r in trial), flush=True)
    save_json(args.out / "report.json", dict(simulator_sha256=digest, inputs=runner.key(cases),
              counts=Counter(r["status"] for r in trial), ticks=sum(r["checked"] for r in trial), results=trial))
    # Fresh stock observer for historical cases. Its projectile arena must be independent of the snap cases.
    runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
    records = []
    for group in ("base", "point", "followups", "recovery"):
        root = getattr(args, group)
        rows = list(map(json.loads, (root / "parasoul/inputs.jsonl").read_bytes().splitlines()))
        prior = read_report(root, "parasoul", rows)
        if not all(map(gameplay_match, prior["results"])):
            raise ValueError(f"{group}: require complete game agreement in the baseline")
        lookup = {r["id"]: r for r in prior["results"]}
        cache = {"point": args.point_cache, "followups": args.supplement}.get(group, args.cache)
        selected = list(samples(group, rows))
        primary = host(binary, args.data, selected, False)
        rollback = host(binary, args.data, selected, True)
        for case in selected:
            result = lookup[case["id"]]
            bank = cache / result["reference_bank"] / (runner.key(case) + ".z")
            frames, events, jumps = trace(runner.oracle, case)
            if runner.read_trace(bank) != (frames, None):
                raise ValueError(f"{case['id']}: selection observer changed the native replay")
            result = runner.compare(case, primary[case["id"]], rollback[case["id"]], frames, None)
            if not gameplay_match(result):
                raise ValueError(f"{case['id']}: changed gameplay in historical sample {result}")
            records.append(dict(group=group, id=case["id"], select=events, ticks=len(frames),
                                jump_slots=jumps, input=runner.key(case), native=runner.key(frames)))
        print(group, len(selected), "replayed through final tick", flush=True)
        save_rows(args.out / "observed.jsonl", records)
    return 0 if all(map(gameplay_match, trial)) else 1


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--cache", type=Path, default=ROOT / "build/.roster-reference")
    parser.add_argument("--point-cache", type=Path, required=True)
    for name in ("base", "point", "recovery", "followups", "supplement", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    return parser.parse_args()


if __name__ == "__main__":
    roster_recovery.roster_native.install()
    raise SystemExit(replay(arguments()))
