"""Compare mirror normals at first contact, using both orders in the x86 image.

This is an impact diagnostic. It does not infer the original scene's ordering
of simultaneous reactions or continue the trade through recovery.
"""

from __future__ import annotations

import argparse
from collections import Counter
import importlib
import inspect
import json
from pathlib import Path
import struct

from filia_reference import UnsupportedTransition
from roster_inventory import CHARACTERS, DEFAULT_DATA, ROOT, load_table
from roster_scenarios import generate_scenarios
from roster_fast import FastRosterReference

runner = importlib.import_module("compare-roster")


def prepare(collision, point, side):
    # Unlike the normal single-contact packer, preserve both live outgoing
    # descriptors and both box groups, including shared mirror frame pointers.
    native, actor, hit = collision.native, point.actor, point.hit
    if (not collision.contact_supported(point) or hit["height"] & 4 or
            hit["hit_flags"] & 4 or hit["child_on_hit"] != -2):
        raise UnsupportedTransition("nonstandard mirror strike")
    descriptor = actor + 0xc00
    native.put(descriptor, "IfHhHHH8B", hit["effect"], hit["minimum_scaling"], hit["stun"],
               -2, hit["damage"], hit["chip"], hit["stop"], hit["reaction"], hit["height"],
               *hit["responses"], hit["strength"], (hit["hit_flags"] >> 5) | ((hit["extra_flags"] & 31) << 3))
    incoming = descriptor + 0x340, descriptor + 0x380
    native.cpu.mem_write(incoming[0], bytes(0x80))
    native.put(descriptor + 0x1c, "III", *incoming, 0)
    native.put(descriptor + 0x2c, "f", hit["meter"])
    native.put(actor + 0x2fc, "ii", int(point.x), int(point.y + native.floor))
    native.put(actor + 0x2f4, "ff", point.x, point.y + native.floor)
    native.put(actor + 0x280, "ff", point.x, point.y + native.floor)
    native.put(actor + 0x346, "H", point.support)
    geometry = collision.geometry(point)
    native.put(actor + 0x3c4, "4i", *(geometry[2][0] if geometry[2] else (0, 0, 0, 0)))
    sprite = collision.scratch + 0x5000 + 0x2000 * side
    for index, boxes in enumerate(geometry[:2]):
        start = sprite + 0x100 + index * 0xf00
        end = start + len(boxes) * 16
        if end > start + 0xf00:
            raise ValueError("Too many trade rectangles")
        for i, box in enumerate(boxes):
            native.put(start + i * 16, "4i", *box)
        native.put(sprite + 0x68 + index * 12, "3I", start, end, end)
    native.put(collision.native_frame(point) + 4, "I", sprite)
    native.put(actor + 0x366, "B", 64)
    return dict(zip(incoming, hit["scripts"][:2], strict=True))


def contact(collision, source, target):
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP
    native, cpu = collision.native, collision.cpu
    output = collision.scratch + 0x4100
    native.put(0, "I", 0)
    cpu.mem_write(output, bytes(20))
    native.put(native.stack, "7I", native.stop, target.actor, output, output + 8, output + 12, output + 16, 1)
    cpu.reg_write(UC_X86_REG_ECX, source.actor)
    cpu.reg_write(UC_X86_REG_ESP, native.stack)
    cpu.emu_start(0x49e470, 0x4a1269, count=250000)
    if cpu.reg_read(UC_X86_REG_EIP) != 0x4a1269:
        raise RuntimeError("Native strike did not reach the common return")
    if not (cpu.reg_read(UC_X86_REG_EAX) & 255) or cpu.mem_read(output + 16, 1)[0]:
        raise UnsupportedTransition("original did not accept both strikes")


def advance_until_active(collision, case, pair, prefix):
    """Continue only through symmetric, inactive startup with no possible contacts."""
    first, second = pair
    while not any(p.eligible() for p in pair):
        if (not prefix or any(prefix[-1][key] for key in ("hits", "p2_hits", "blocked", "p2_blocked")) or
                not all(p.current == case["expected_move"] for p in pair) or
                any(p.holding or p.ball or p.spike or p.slot(0x34) or
                    collision.cpu.mem_read(p.actor + 0x33f, 1)[0] for p in pair) or
                len(prefix) + 1 >= len(case["frames"])):
            raise UnsupportedTransition("unmodeled inactive startup")
        # Black Dahlia c.LK installs damage on record 1, but the first
        # attack rectangle only becomes eligible several records later.
        frame = dict(first.snapshot(), tick=len(prefix), hits=0, blocked=0, stop=0,
                     life=int(first.slot(0x40)), p2_hits=0, p2_blocked=0, p2_stop=0,
                     p2_life=int(second.slot(0x40)), p2_x=second.x, p2_y=second.y,
                     p2_pose=second.pose, p2_facing=int(second.right),
                     p2_vx=second.slot(0x9e) * second.sign, p2_vy=second.slot(0x9f))
        frame.update(collision.extra_fields(first, second))
        prefix.append(frame)
        first.viewport.pair(first, second, False)
        first.enemy_x, second.enemy_x = second.x, first.x
        first.set(8, int(second.threat))
        second.set(8, int(first.threat))
        p1, p2 = case["frames"][len(prefix)]
        first.advance(p1)
        second.advance(p2)
        collision.push_force(first, second)
        collision.push_force(second, first)
        collision.tick_stun(first)
        collision.tick_stun(second)
        collision.separate(first, second)


def incoming(ref, case, order):
    # The paired reference stops before either strike is consumed.
    pair, prefix = [], []
    create = ref.collision.participants

    def participants(*args):
        pair.extend(create(*args))
        return pair

    ref.collision.participants = participants
    try:
        prefix.extend(ref.run_case(case))
    except UnsupportedTransition as exc:
        if str(exc) != f"tick {len(prefix)}, simultaneous strikes":
            raise
    else:
        raise UnsupportedTransition("no simultaneous descriptors")
    finally:
        ref.collision.participants = create
    advance_until_active(ref.collision, case, pair, prefix)
    if len(pair) != 2 or not all(p.current == case["expected_move"] and p.eligible() for p in pair):
        raise UnsupportedTransition("both requested attacks must be eligible")
    before = [p.snapshot() for p in pair]
    collision, cpu = ref.collision, ref.collision.cpu
    scripts = [prepare(collision, p, i) for i, p in enumerate(pair)]
    # The scene's mode-1 loop calls 005899f0 for each recipient. It finishes
    # contact detection before dispatching either incoming script. Test both
    # possible player orders from a clean replay, including the active latch.
    for side in order:
        contact(collision, pair[side], pair[1 - side])
    for side in order:
        target = pair[1 - side]
        flags = cpu.mem_read(target.actor + 0x366, 1)[0]
        address, = struct.unpack("<I", cpu.mem_read(target.actor + 0x380, 4))
        if flags & 3 != 1 or address not in scripts[side]:
            raise UnsupportedTransition("non-strike or unexpected incoming script")
        target.incoming = scripts[side][address]
        target.set(6, 1)
        collision.native.put(target.actor + 0x366, "B", flags & ~3)
        collision.source_direction(target)
        target.animate()
        prior_life = prefix[-1]["p2_life" if side == 0 else "life"]
        if target.incoming is not None or target.slot(0x40) >= prior_life:
            raise UnsupportedTransition("reaction without incoming damage")
    impact = [dict(p.snapshot(), stop=int(p.slot(0x34)), life=int(p.slot(0x40))) for p in pair]
    return prefix, before, impact


def original(ref, case):
    try:
        first, start, impact = incoming(ref, case, (0, 1))
        second, check, reverse = incoming(ref, case, (1, 0))
    except UnsupportedTransition as exc:
        return dict(reason=str(exc))
    if first != second or start != check:
        raise RuntimeError(f"Different pre-contact states for {case['id']}")
    if impact != reverse:
        return dict(reason="impact depends on original processing order", forward=impact, reverse=reverse)
    left, right = impact
    row = dict(left, tick=len(first), blocked=0, hits=1, p2_blocked=0, p2_hits=1,
               **{"p2_" + k: v for k, v in right.items()})
    return dict(before=start, prefix=first, impact=row)


def compare(case, native, host, restored):
    row = dict(id=case["id"], player=case["player"], facing_right=case["facing_right"])
    if "reason" in native:
        return dict(row, status="unsupported", reason=native["reason"])
    tick = native["impact"]["tick"]
    actual = host[tick]
    if not tick or not all(actual[p + "hits"] == 1 and not actual[p + "blocked"] and
                           not host[tick - 1][p + "hits"] and
                           any(r[p + "move"] == case["expected_move"] for r in host[:tick])
                           for p in ("", "p2_")):
        row["outcome_error"] = "both requested moves must connect on the measured tick"
    expected = native["prefix"] + [native["impact"]]
    probe = dict(case, frames=case["frames"][:tick + 1])
    comparison = runner.filia.compare(probe, host[:tick + 1], expected, None)
    if host != restored:
        row["rollback"] = next(i for i, (a, b) in enumerate(zip(host, restored, strict=True)) if a != b)
    if "first" in comparison:
        row["first"] = comparison["first"]
    row.update(tick=tick, original=native["impact"], host=actual, before=native["before"])
    row["status"] = ("different" if any(k in row for k in ("first", "rollback", "outcome_error"))
                     else "matched")
    return row


def reference_inputs(args, dump):
    # Hash the native image and archive once per sweep. The roster runner
    # configures the same adapter chain in every emulator.
    inputs = runner.dependencies(args, dump)
    inputs[Path(__file__).name] = runner.filia.digest(Path(__file__))
    inputs["configure"] = runner.key(inspect.getsource(runner.configure))
    for name, adapter in vars(runner).items():
        if name.startswith("roster_") and inspect.ismodule(adapter):
            path = Path(adapter.__file__)
            inputs[path.name] = runner.filia.digest(path)
    return inputs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--build", type=Path, default=ROOT / "build/parity-release")
    parser.add_argument("--out", type=Path, default=ROOT / "build/roster-trades")
    parser.add_argument("--inventory", type=Path, help="Reuse the exported JSONL input streams")
    parser.add_argument("--fresh", action="store_true")
    parser.set_defaults(fast=True)
    args = parser.parse_args()
    dump = args.build / ("skullgirls-foit-dump" + runner.EXT)
    binary = args.build / ("filia-trace" + runner.EXT)
    simulator = runner.filia.digest(binary)
    cache = args.out / ".reference"
    cache.mkdir(exist_ok=True, parents=True)
    totals = Counter()
    ref = None
    dependencies = reference_inputs(args, dump)
    groups = {}
    for slug in args.character or CHARACTERS:
        if args.inventory:
            inputs = map(json.loads, (args.inventory / (slug + ".jsonl")).read_bytes().splitlines())
        else:
            inputs = generate_scenarios(load_table(slug, dump, args.data), opponents=(slug,))
        rows = [c for c in inputs if c["intent"] == "trade"]
        runner.validate(rows)
        if (len(rows) != 8 or any(c["character"] != slug or c["opponent"] != slug for c in rows) or
                {(c["id"].split(".")[3], c["player"], c["facing_right"]) for c in rows} !=
                {(a, p, f) for a in ("s-lp", "c-lk") for p in (1, 2) for f in (False, True)}):
            raise ValueError(f"Expected mirror trade probes for {slug}")
        groups[slug] = rows
    batch = [r for rows in groups.values() for r in rows]
    host = runner.host(binary, args.data, batch, False)
    restored = runner.host(binary, args.data, batch, True)
    for slug, rows in groups.items():
        path = cache / (runner.key([dependencies, rows]) + ".json")
        if args.fresh or not path.exists():
            if ref is None:
                ref = FastRosterReference(args.exe, dump, args.data, args.modules)
                runner.configure(ref)
            native = {r["id"]: original(ref, r) for r in rows}
            runner.save(path, runner.encode(native))
        else:
            native = json.loads(path.read_bytes())
        results = [compare(r, native[r["id"]], host[r["id"]], restored[r["id"]]) for r in rows]
        counts = Counter(r["status"] for r in results)
        totals.update(counts)
        if simulator != runner.filia.digest(binary):
            raise RuntimeError("The trace binary changed during replay")
        output = dict(character=slug, simulator_sha256=simulator, dependencies=dependencies,
                      fixture="first mirror impact in both contact orders", reference=path.stem,
                      cases=len(rows), counts=counts, results=results)
        runner.save(args.out / (slug + ".json"), json.dumps(output, indent=2, allow_nan=False).encode())
        print(slug, dict(counts), flush=True)
    if dependencies != reference_inputs(args, dump):
        raise RuntimeError("Native dependencies changed during trade replay")
    print("First contacts only", dict(totals))
    return 1 if totals["different"] else 2 if totals["unsupported"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
