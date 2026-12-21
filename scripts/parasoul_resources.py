"""Check Parasoul's charged commands, repeat locks, tear rotation and both team meters."""

import argparse
from collections import Counter
from contextlib import contextmanager
import json
from pathlib import Path
import struct
import subprocess
from unittest.mock import patch

from filia_inventory import mirror
from filia_reference import UnsupportedTransition
from roster_inventory import DEFAULT_DATA, ROOT
import roster_entities
import roster_projectiles
from roster_reserve_tools import runner

TEAR_FIELDS = ("move", "record", "limit", "slot", "timer", "x", "y")
FIELDS = {"meter", "tear_count", "tear_slot", "shot_lock", "egret_lock",
          *(f"tear_{i}_{key}" for i in range(4) for key in TEAR_FIELDS)}
REQUIRED = {p + k for p in ("", "p2_") for k in FIELDS}
CHARGES = ((1, 16, 210), (1, 32, 211), (1, 64, 212),
           (1, 128, 215), (1, 256, 216), (1, 512, 217),
           (4, 128, 183), (4, 256, 184), (4, 512, 185))


def commands():
    # Each new toss group begins after the three-shot recovery. Use a
    # fresh press every three ticks to request medium and heavy followups.
    for key in (128, 256, 512):
        masks = [0] * 414
        for tick in (6, 86, 166):
            masks[tick-2:tick+1] = [4, 5, 1 | key]
            for t in range(tick + 3, tick + 60, 3):
                masks[t] = key
        yield f"tears-{key}", masks, 1080, 189, "move", "rotation"
    for direction, key, target in CHARGES:
        finish = (8 if direction == 4 else 2) | key
        for length in (35, 36):
            masks = [0] * 4 + [direction] * length + [finish]
            masks.extend([0] * (4 if length == 35 else 180))
            yield (f"charge-{direction}-{key}-{length}", masks, 970, target,
                   "reject" if length == 35 else "move", "charge")
    # Hold back continuously during recovery. Each late followup uses
    # exactly the same masks as its early control, with a longer hold.
    for key, target, first, last in ((16, 210, 87, 111), (128, 215, 95, 350), (256, 216, 95, 350)):
        for tick, category in ((first, "locked"), (last, "rearmed")):
            masks = [0] * 4 + [1] * 36 + [2 | key] + [1] * (tick - 41) + [2 | key] + [0] * 6
            yield f"lock-{key}-{tick}", masks, 970, target, "move", category


def scenarios():
    for label, masks, gap, target, intent, category in commands():
        for other in ("parasoul", "filia"):
            for player in (1, 2):
                for right in (True, False):
                    values = masks if right else [mirror(v) for v in masks]
                    yield dict(id=f"parasoul.vs-{other}.p{player}.{label}.{'r' if right else 'l'}",
                               character="parasoul", opponent=other, player=player, gap=gap,
                               facing_right=right == (player == 1), meter=[0, 0], intent=intent,
                               expected_move=target, category=category,
                               frames=[[v, 0] if player == 1 else [0, v] for v in values])


def observe(batch, row):
    for side, point in enumerate(batch.pair):
        prefix = "p2_" if side else ""
        active = point.tables.arguments[2] == "parasoul"
        flags, = struct.unpack("<I", point.native.cpu.mem_read(point.actor + 0x2c4, 4))
        values = dict(meter=point.slot(0x42),
                      tear_count=point.slot(0x63) if active else 0,
                      tear_slot=point.slot(0x64) if active else 0,
                      shot_lock=int(active and bool(flags & (1 << 22))),
                      egret_lock=int(active and bool(flags & (1 << 24))))
        bodies = [q for q in batch.objects if q.alive and q.child == 34] if side == batch.owner else []
        if len(bodies) > 4:
            raise UnsupportedTransition(f"tick {row['tick']}, more than four simultaneous tears")
        for i in range(4):
            sample = (-1, 0, 0, 0, 0, 0, 0)
            if i < len(bodies):
                q = bodies[i]
                sample = (q.current, q.previous, q.slot(0x7c), q.slot(0x86), q.slot(0xae), q.x, q.y)
            for key, value in zip(TEAR_FIELDS, sample, strict=True):
                values[f"tear_{i}_{key}"] = value
        row.update({prefix + key: value for key, value in values.items()})


@contextmanager
def instruments():
    publish = roster_projectiles._Batch.publish
    tick = roster_entities._Child.tick

    def record(batch, row):
        publish(batch, row)
        observe(batch, row)

    def egret(body):
        if body.index in (42, 44) and body.owner.tables.arguments[2] == "parasoul":
            # 0049a60d defers a newborn when 3a is zero. The combat
            # _Body already does this before super().tick() for Dive.
            if body.index == 42 and not getattr(body, "called", False):
                body.called = True
                if not body.slot(0x3a):
                    return
            # Leap reads the vertical exit at +38. The stage pass at
            # 0049bc5c writes it together with the horizontal exit at +34.
            v = body.owner.viewport
            v.actor(v.rider, body.manager.side, body.x, body.y, body.right, body.fighter["camera_bounds"])
            body.set(0x0d, v.edge(v.rider))
            body.set(0x0e, v.get(v.rider + 0x38, "f")[0])
            for i, value in enumerate(v.get(v.base + 0x23c, "4f")):
                body.set((0x0f, 0x10, 0x12, 0x11)[i], value)
        return tick(body)

    # Nine independent arcs and nine settled bodies. Keep a fresh actor
    # arena per birth rather than recycling memory while pointers are live.
    with patch.object(roster_projectiles, "_COUNT", 18), \
            patch.object(roster_projectiles._Batch, "publish", record), \
            patch.object(roster_entities._Child, "tick", egret):
        yield


def verify(case, rows):
    """Require actual command and resource transitions for the measured input."""
    pre = "" if case["player"] == 1 else "p2_"
    target = case["expected_move"]
    moves = [r[pre + "move"] for r in rows]
    entered = [i for i, m in enumerate(moves) if m == target and (not i or moves[i-1] != m)]
    if case["intent"] == "reject":
        return not entered
    if case["category"] == "rotation":
        counts = [r[pre + "tear_count"] for r in rows]
        births = [i for i in range(1, len(rows)) if counts[i] != counts[i-1]]
        live = [sum(r[f"{pre}tear_{i}_move"] >= 0 for i in range(4)) for r in rows]
        return (entered == [6, 86, 166] and max(live) == 4 and live[-1] == 0 and
                [counts[i] for i in births] == list(range(1, 10)) and
                all(r[pre + "tear_slot"] == r[pre + "tear_count"] % 7 for r in rows))
    if not entered or entered[0] != 40:
        return False
    if case["category"] == "charge":
        return True
    trigger = len(rows) - 7
    locked = case["category"] == "locked"
    field = "shot_lock" if target == 210 else "egret_lock"
    return (entered == ([40] if locked else [40, trigger]) and
            any(r[pre + field] for r in rows[40:trigger]) and bool(rows[trigger-1][pre + field]) == locked)


def host(binary, data, cases, restore):
    mode = "--roster-resources" + ("-restore" if restore else "")
    raw = subprocess.check_output([binary, data, mode], input="".join(runner.serialize(cases)).encode())
    return runner.filia.parse(raw, cases)


def dependencies(args, dump):
    sources = runner.dependencies(args, dump, "parasoul")
    for module in (__file__, runner.__file__, runner.filia.__file__, roster_projectiles.__file__,
                   roster_entities.__file__):
        path = Path(module)
        sources[path.name] = runner.filia.digest(path)
    return sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--build", type=Path, default=ROOT / "build/parity-release")
    parser.add_argument("--out", type=Path, default=ROOT / "build/parasoul-resources")
    parser.add_argument("--fresh", action="store_true")
    parser.set_defaults(fast=True)
    args = parser.parse_args()
    dump = args.build / ("skullgirls-foit-dump" + runner.EXT)
    binary = args.build / ("filia-trace" + runner.EXT)
    simulator = runner.filia.digest(binary)
    sources = dependencies(args, dump)
    bank = args.out / "original" / runner.key(sources)
    bank.mkdir(parents=True, exist_ok=True)
    cases = list(scenarios())
    runner.validate(cases)
    runner.save(args.out / "inputs.jsonl", b"".join(runner.encode(c) + b"\n" for c in cases))
    results = []
    cached = 0
    started = False
    with instruments():
        for pos in range(0, len(cases), 8):
            group = cases[pos:pos + 8]
            traces = {}
            for c in group:
                path = bank / (runner.key(c) + ".z")
                if args.fresh or not path.is_file():
                    if not started:
                        runner.init_oracle(args.exe, dump, args.data, args.modules, True)
                        started = True
                    runner.write_trace(runner.oracle, c, path)
                else:
                    cached += 1
                traces[c["id"]] = path
            actual = host(binary, args.data, group, False)
            restored = host(binary, args.data, group, True)
            for c in group:
                key = c["id"]
                original, reason = runner.read_trace(traces[key])
                if any(not REQUIRED <= r.keys() for r in original):
                    raise ValueError(f"Missing resource fields in {key}")
                result = runner.compare(c, actual[key], restored[key], original, reason)
                result["original_sha256"] = runner.filia.digest(traces[key])
                if not reason and not verify(c, original):
                    result["outcome_error"] = "Missing required resource or command transition"
                    if result["status"] == "matched":
                        result["status"] = "unreached"
                results.append(result)
            print(group[0]["id"], dict(Counter(r["status"] for r in results[-len(group):])), flush=True)
    if simulator != runner.filia.digest(binary) or sources != dependencies(args, dump):
        raise RuntimeError("Parasoul resource dependencies changed during replay")
    counts = Counter(r["status"] for r in results)
    report = dict(cases=len(results), counts=counts, checked=sum(r["checked"] for r in results),
                  frames=sum(len(c["frames"]) for c in cases), cached=cached, simulator_sha256=simulator,
                  reference_key=runner.key(sources), reference_hashes=sources, inputs_key=runner.key(cases),
                  rollback_differences=sum("rollback" in r for r in results), results=results)
    runner.save(args.out / "report.json", (json.dumps(report, indent=2, allow_nan=False) + "\n").encode())
    print(dict(counts), report["checked"], "ticks,", cached, "cached")
    return int(counts["matched"] != len(cases))


if __name__ == "__main__":
    raise SystemExit(main())
