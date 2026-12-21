"""Measure stopped Annie, Fukua and Painwheel entrance endings without changing their prior banks."""

import argparse
from collections import Counter
import json
from pathlib import Path
import struct
import subprocess
import sys
import zlib

import roster_intro_native as native
from roster_intros import ROOT, compare, host, runner
from roster_fast import FastRosterReference


def sentinel(scene, request):
    """Follow the original factory's unsigned bounds check. A rejected child has no actor."""
    from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_ESP

    n = scene.placement
    raw = getattr(n.cpu, "cpu", n.cpu)
    context = raw.context_save()
    try:
        parent, definition = n.entity + 0x6000, n.entity + 0x7000
        n.put(parent + 0x2D4, "I", parent)
        n.put(parent + 0x330, "I", definition)
        n.put(definition + 0x348, "I", len(scene.table.fighter["children"]))
        n.put(n.stack, "II", n.stop, request["child"])
        n.cpu.reg_write(UC_X86_REG_ESP, n.stack)
        n.cpu.reg_write(UC_X86_REG_ECX, parent)
        n.run(0x49A260, 0x49A63A)
        if n.cpu.reg_read(UC_X86_REG_EIP) != 0x49A63A:
            raise ValueError("The supposed sentinel did not reach the factory's rejection branch")
    finally:
        raw.context_restore(context)


def marker_limit(obj, markers):
    """Verify the measured marker sequence against the x86 outer loop before continuing."""
    from unicorn import UC_HOOK_CODE
    from unicorn.x86_const import (
        UC_X86_REG_EBP,
        UC_X86_REG_ECX,
        UC_X86_REG_EDI,
        UC_X86_REG_EIP,
        UC_X86_REG_ESI,
        UC_X86_REG_ESP,
        UC_X86_REG_XMM4,
    )

    n = obj.native
    cpu = getattr(n.cpu, "cpu", n.cpu)
    saved = cpu.context_save()
    stack = bytes(cpu.mem_read(n.stack - 0x340, 0x350))
    calls = []
    if len(markers) != 501 or any(not duration or flags & 16 for duration, flags in markers):
        raise ValueError("The prop did not reach the native marker boundary")

    def scan(uc, pc, size, data):
        if uc.reg_read(UC_X86_REG_ECX) != obj.actor or len(calls) >= len(markers):
            raise ValueError("Unexpected scan in Painwheel's terminal setup")
        sp = uc.reg_read(UC_X86_REG_ESP)
        (ret,) = struct.unpack("<I", uc.mem_read(sp, 4))
        duration, flags = markers[len(calls)]
        calls.append(ret)
        # Each actual record has already run. Feed its observed rescan
        # and removal flags to the native loop's surrounding control flow.
        n.put(obj.actor + 0xE8, "f", duration)
        n.put(obj.actor + 0x366, "B", flags)
        uc.reg_write(UC_X86_REG_ESP, sp + 8)
        uc.reg_write(UC_X86_REG_EIP, ret)

    hook = cpu.hook_add(UC_HOOK_CODE, scan, begin=0x499980, end=0x499980)
    try:
        cpu.reg_write(UC_X86_REG_ESI, obj.actor)
        cpu.reg_write(UC_X86_REG_ESP, n.stack - 0x300)
        cpu.reg_write(UC_X86_REG_EBP, n.stack)
        n.put(n.stack + 8, "I", 0)
        cpu.ctl_flush_tb()
        n.run(0x498E82, 0x498ED1)
        if calls != [0x498E8D] + [0x498EBC] * 500 or cpu.reg_read(UC_X86_REG_EDI) != 500:
            raise ValueError("The original marker pass count changed")
    finally:
        cpu.hook_del(hook)
        cpu.mem_write(n.stack - 0x340, stack)
        cpu.context_restore(saved)
        cpu.ctl_flush_tb()

    # Resume the same timer and motion path as Actor.advance. This only
    # applies to the last setup prop on the actor's final entrance tick.
    n.cpu.reg_write(UC_X86_REG_ESI, obj.actor)
    n.cpu.reg_write(UC_X86_REG_XMM4, 0)
    n.run(0x49B931, 0x49BA07)
    obj.x, obj.y, vx, vy, obj.support = n.step(
        obj.x,
        obj.y,
        obj.slot(0x9E),
        obj.slot(0x9F),
        obj.slot(0x8E),
        obj.support,
        obj.slot(0x36),
        obj.slot(0x37),
        obj.slot(0x3B),
        obj.sign,
        (obj.slot(0xCA), obj.slot(0xCB)),
        collide=bool(obj.slot(0xA2)),
    )
    obj.set(0x9E, vx)
    obj.set(0x9F, vy)


class Endings(native.Entrance):
    def __init__(self, oracle, name, grid):
        super().__init__(oracle, name)
        self.grid = grid
        self.events = []

    def glowball(self, obj, owner):
        pose = owner.move["frames"][owner.snapshot()["record"]]["sprites"][1]
        if pose != 5 or owner.current != 21 or owner.slot(0x87) != 0:
            raise ValueError("Unmeasured owner pose for the Glowball")
        columns, rows, used, *mask = self.grid
        count = columns * rows
        if (
            (columns, rows, used) != (18, 21, 195)
            or len(mask) != (count + 7) // 8
            or sum(i.bit_count() for i in mask) != used
        ):
            raise ValueError("Unexpected Fukua sprite 5 tile grid")
        # 0049C0D0 chooses a real occupied tile. A points-only sprite
        # would instead take the fallback at 0049C1D2.
        n = self.native
        sprite = self.oracle.collision.sprite(self.table, pose)
        layer = self.table.allocate(0x100 + len(mask))
        n.put(layer, "4H", count, columns, rows, used)
        n.put(layer + 0x2C, "I", layer + 0x100)
        n.cpu.mem_write(layer + 0x100, bytes(mask))
        n.put(sprite + 8, "I", layer)
        self.attach(obj, owner)
        if obj.slot(0x39) != 0:
            raise ValueError("Attachment 4 did not clear")
        self.events.append(dict(child=15, pose=pose, mode=4, x=obj.x, y=obj.y))

    def actor(self, slot, deck, side, right):
        obj = super().actor(slot, deck, side, right)
        index = next((i for i, d in self.children.items() if d is deck), None)
        if self.name == "annie":
            frame = obj.apply_frame

            def filter_sentinel(record, *, variant=False):
                kept = []
                for request in record["spawns"]:
                    if request["child"] == 65535:
                        sentinel(self, request)
                        self.events.append(dict(rejected=65535))
                    else:
                        kept.append(request)
                return frame(dict(record, spawns=kept), variant=variant)

            obj.apply_frame = filter_sentinel
        if self.name == "fukua" and index == 15:
            sample = obj.frame

            def link():
                row = sample()
                if obj.slot(0x39) == 4:
                    owner = obj.source
                    while hasattr(owner, "source"):
                        owner = owner.source
                    self.glowball(obj, owner)
                    row[4:6] = obj.x, obj.y
                return row

            obj.frame = link
        if self.name == "painwheel" and index == 34:
            apply, advance = obj.apply_record, obj.advance
            markers = []

            def observe(record):
                apply(record)
                markers.append((obj.slot(0x3A), obj.native.cpu.mem_read(obj.actor + 0x366, 1)[0]))

            def finish(keys):
                markers.clear()
                try:
                    advance(keys)
                except native.UnsupportedTransition as exc:
                    if str(exc) != "exhausted 501 marker passes in StartState" or obj.source.slot(0x87) != 0:
                        raise
                    marker_limit(obj, markers)
                    self.events.append(dict(child=34, scans=len(markers)))

            obj.apply_record = observe
            obj.advance = finish
        return obj


def run(args, name, grid, sources):
    baseline = args.baseline / name
    prior = json.loads((baseline / "report.json").read_bytes())
    cache = baseline / (runner.key([name, prior["sources"]]) + ".z")
    saved = json.loads(zlib.decompress(cache.read_bytes()))
    cases = saved["cases"]
    if (
        saved["sources"] != prior["sources"]
        or saved["character"] != name
        or saved["key"] != prior["original"]
        or runner.key(cases) != prior["original"]
        or any(sources.get(k) != v for k, v in saved["sources"].items())
    ):
        raise ValueError(f"Reference or source mismatch: {cache}")
    oracle = FastRosterReference(args.exe, args.dump, args.data, args.modules)
    scene = Endings(oracle, name, grid)
    events = {}
    for key, old in cases.items():
        if not old["reason"]:
            continue
        _, v, side, right = key.split(".")
        scene.events = []
        info = native.capture(scene, int(side), int(right), int(v))
        count = len(old["rows"])
        if runner.encode(info["rows"][:count]) != runner.encode(old["rows"]):
            raise ValueError(f"Changed native prefix: {key}")
        if (
            info["reason"]
            or len(info["rows"]) != count + 1
            or info["rows"][-1]["body"][10] != 0
            or len(scene.events) != 1
        ):
            raise ValueError(f"Unverified ending in {key}: {info['reason']}, {scene.events!r}")
        events[key] = dict(prefix=count, previous_stop=old["reason"], events=scene.events)
        old.update(info)
    out = args.out / name
    binary = args.build / ("intro-moves-test" + runner.EXT)
    h = host(binary, args.data, name, cases, output=out)
    replay = host(binary, args.data, name, cases, True, out)
    results = []
    for key in cases:
        result = compare(cases, key, h[key], replay[key])
        # A recorded child-count discrepancy still has a first difference,
        # but there is no positional pair for the absent prop. Keep both
        # facts visible, including on a previously differing Annie probe.
        result["incomplete_positions"] = any(
            field.endswith(".count") or field == "scene" for field in result["fields"]
        )
        if key in events:
            result.update(events[key])
            if name == "fukua" and (not result["ended"] or result["body"] != result["prefix"]):
                raise ValueError(
                    f"Glowball became observable in {key}. Check the live prop before comparing."
                )
            if name == "fukua":
                result["terminal_position"] = "native only, both intros removed"
        results.append(result)
    (out / "native.z").write_bytes(zlib.compress(runner.encode(cases)))
    report = dict(
        character=name,
        host=runner.filia.digest(binary),
        original=runner.key(cases),
        baseline=prior["original"],
        sources=sources,
        results=results,
    )
    (out / "report.json").write_bytes(runner.encode(report))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--reader", type=Path, required=True)
    parser.add_argument("--build", type=Path, default=ROOT / "build/roster-w47")
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument(
        "--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe"
    )
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    args.fast = True
    args.dump = args.dump or args.build / ("skullgirls-foit-dump" + runner.EXT)
    if args.baseline.resolve() == args.out.resolve():
        raise ValueError("Use a separate output directory to preserve the original stop reports")
    sources = runner.dependencies(args, args.dump)
    for path in [
        Path(__file__),
        args.reader,
        args.data / "characters-art.gfs",
        ROOT / "tests/roster_intro_occupancy.cpp",
        *(
            ROOT / "scripts" / (name + ".py")
            for name in (
                "roster_intros",
                "roster_intro_native",
                "roster_anchors",
                "roster_entities",
                "roster_umbrella_intro",
                "roster_hunger",
            )
        ),
    ]:
        sources[path.name] = runner.filia.digest(path)
    grid = list(map(int, subprocess.check_output([args.reader, args.data], timeout=120).split()))
    counts = Counter()
    extended = Counter()
    summary = {}
    for name in ("fukua", "painwheel", "annie"):
        result = run(args, name, grid, sources)
        rows = result["results"]
        stats = Counter(x["status"] for x in rows)
        counts.update(stats)
        extended.update(x["status"] for x in rows if "prefix" in x)
        summary[name] = dict(
            counts=stats,
            body=sum(x["body"] for x in rows),
            props=sum(x["props"] for x in rows),
            incomplete_positions=sum(x["incomplete_positions"] for x in rows),
            rollback=sum(x["rollback"] for x in rows),
        )
        print(name, summary[name], flush=True)
    report = dict(characters=summary, counts=counts, extended=extended, sources=sources, host=result["host"])
    (args.out / "report.json").write_bytes(runner.encode(report))
    return int(counts["matched"] != sum(counts.values()))


if __name__ == "__main__":
    sys.exit(main())
