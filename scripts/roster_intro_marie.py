"""Replay Marie's mirror entrance props in a shared, creation-ordered stage."""

import argparse
from copy import copy
import json
from pathlib import Path
import sys
import zlib

import roster_intro_merge as merge
import roster_intro_beowulf as paired
import roster_intro_rider as rider
from roster_intro_native import OriginalCamera, SLOTS, Despawn, spawn_at, UnsupportedTransition, capture
from roster_intro_points import PointEntrance
from roster_intros import ROOT, runner, compare, host


NAME = "marie"


class Stage(PointEntrance):
    def __init__(self, oracle):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_ECX

        super().__init__(oracle, NAME)
        self.native.cpu.mem_map(0x1A000000, 0x4000000)
        self.cpu = getattr(self.native.cpu, "cpu", self.native.cpu)

        def draw(cpu, address, size, data):
            self.draws.append([self.tick, self.side, cpu.reg_read(UC_X86_REG_ECX),
                               int.from_bytes(cpu.mem_read(0xC5EFE4, 4), "little")])

        self.cpu.hook_add(UC_HOOK_CODE, draw, begin=0x48BE70, end=0x48BE70)

    def actor(self, slot, table, side, right):
        merge.check(slot < 256, "Marie prop arena exhausted")
        # A distinct live actor, script stack and command scratch for each
        # creation. The ordinary actor factory has a 64-slot upper bound.
        saved = self.native
        self.native = copy(saved)
        self.native.entity = 0x1A000000 + side * 0x2000000 + slot * 0x20000
        try:
            obj = super().actor(0, table, side, right)
        finally:
            self.native = saved
        if slot:
            self.native.put(obj.actor + 0x2D8, "I", self.bodies[1 - side].actor)
            self.live[obj.actor] = obj
            apply = obj.apply_frame

            def frame(record, *, variant=False):
                if record["destroy"]:
                    self.removed.append((obj, record["serialized_flags"]))
                apply(record, variant=variant)

            obj.apply_frame = frame
        return obj

    def retire(self):
        from unicorn.x86_const import (
            UC_X86_REG_ECX, UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_ESI,
            UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP,
        )

        n, cpu = self.native, self.cpu
        saved = cpu.context_save()
        stack = self.placement.entity + 0x8000
        record = stack + 0x2000
        try:
            for dying, flags in self.removed:
                del self.live[dying.actor]
                children = [obj for obj in self.live.values() if obj.source is dying]
                if not children:
                    continue
                # Convert the actual serialized byte, then pass the marker
                # through the original retirement-bit path before reparenting.
                merge.check(flags & 0x200, "Not a destruction marker")
                n.put(stack + 0x13, "B", (flags >> 8) & 255)
                n.put(record + 0x1C, "B", 0)
                cpu.reg_write(UC_X86_REG_ESP, stack)
                cpu.reg_write(UC_X86_REG_EDI, record)
                n.run(0x44E389, 0x44E3AF)
                merge.check(cpu.mem_read(record + 0x1C, 1)[0] & 0x80, "Missing native destruction bit")
                cpu.reg_write(UC_X86_REG_EBP, stack)
                cpu.reg_write(UC_X86_REG_EDX, record)
                n.put(stack - 0x2E4, "I", 0)
                n.run(0x49AC9C, 0x49ACB7)
                cpu.reg_write(UC_X86_REG_ESI, dying.actor)
                n.run(0x49B318, 0x49B32B)
                merge.check(cpu.mem_read(dying.actor + 0x366, 1)[0] & 0x30 == 0x10,
                            "Unexpected retirement state")
                # Run the death predicate and each affected pointer update
                # on the actual actors. Their arenas are not contiguous.
                cpu.reg_write(UC_X86_REG_EAX, 0)
                cpu.reg_write(UC_X86_REG_ECX, dying.actor)
                cpu.reg_write(UC_X86_REG_EDX, dying.actor + 0x3EC)
                n.run(0x58CAD0, 0x58CB10)
                for child in children:
                    cpu.reg_write(UC_X86_REG_ECX, child.actor)
                    cpu.reg_write(UC_X86_REG_EDX, 0)
                    n.run(0x58CB10, 0x58CB78)
                    replacement = int.from_bytes(cpu.mem_read(child.actor + 0x2E4, 4), "little")
                    merge.check(replacement == dying.source.actor, "Unexpected recipient of the spawner link")
                    self.events.append([self.tick, child.side_id, child.serial, dying.move["name"],
                                        child.move["name"], dying.source.move["name"]])
                    child.source = dying.source
                n.run(0x58CC31, 0x58CC38)
                merge.check(cpu.mem_read(dying.actor + 0x366, 1)[0] & 0x30 == 0x30,
                            "Missing native retirement acknowledgement")
        finally:
            cpu.context_restore(saved)
        self.removed.clear()

    def install(self, actor, side, variant):
        n = self.native
        actor.move = self.clips[variant]
        actor.current = actor.move["index"]
        n.put(actor.actor + 0x2D8, "I", self.bodies[1 - side].actor)
        n.put(actor.actor + 0x2EC, "I", self.table.prepare(actor.current))
        actor.set(0x27, actor.current)
        actor.set(0x87, 2)
        n.put(actor.actor + 0x2C4, "I", 1 << 20)

        def emit(source, request):
            index = request["child"]
            if index >= len(self.table.fighter["children"]):
                raise UnsupportedTransition(f"Shared prop {index}")
            obj = self.actor(len(self.objects) + 1, self.child(index), side, source.right)
            self.placement.cpu.mem_write(self.placement.entity, bytes(0x4800))
            obj.source = source
            obj.origin = source.x, source.y
            obj.x, obj.y = spawn_at(self.placement, source.right, request, *obj.origin,
                                    source.slot(0xA4), source.slot(0xA5))
            obj.enemy_x = actor.enemy_x
            obj.support = int(obj.y <= 0)
            n.put(obj.actor + 0x2D4, "I", actor.actor)
            n.put(obj.actor + 0x2E4, "I", source.actor)
            obj.set(0x1B, 0)
            obj.set(0xA0, obj.x)
            obj.set(0xA1, obj.y + n.floor)
            obj.emit = emit
            obj.dispatch(request["script"])
            obj.side_id = side
            obj.serial = self.ordinal[side]
            self.ordinal[side] += 1
            self.objects.append((index, obj))

        actor.emit = emit

    def step(self, serial, index, obj, row):
        mode = obj.slot(0x39)
        if mode == 1:
            obj.x += obj.source.x - obj.origin[0]
            obj.y += obj.source.y - obj.origin[1]
        elif mode not in (0, 7, 8):
            raise UnsupportedTransition(f"Prop {index} attachment mode {mode}")
        obj.origin = obj.source.x, obj.source.y
        key = f"{index}.{obj.serial}"
        try:
            row[key] = obj.frame()
        except Despawn:
            self.objects[serial] = index, None
            return
        mode = obj.slot(0x39)
        if mode in (7, 8):
            self.attach(obj, self.bodies[self.side] if mode == 7 else obj.source)
            row[key][4:6] = [obj.x, obj.y]
        elif mode not in (0, 1):
            raise UnsupportedTransition(f"Prop {index} attachment mode {mode}")

    def play(self, side, right, variant, limit):
        self.draws, self.removed, self.events, self.objects, self.live = [], [], [], [], {}
        self.tick, self.side = -1, -1
        self.ordinal = [0, 0]
        player = self.actor(0, self.table, side, right)
        other = self.actor(0, self.table, 1 - side, not right)
        other.x, other.enemy_x = player.enemy_x, player.x
        self.bodies = [other, player] if side else [player, other]
        partner = (variant + 1 - 2 * side) % len(self.clips)
        for i, body in enumerate(self.bodies):
            self.install(body, i, variant if i == side else partner)
        merge.check(not self.draws, "Random draw during setup")
        self.native.put(0xC5EFE4, "I", self.seed)
        self.native.put(0xC6DFB4, "I", OriginalCamera.hash("UseAltFramesFrameOverride"))
        for tick in range(limit):
            self.tick = tick
            rows = []
            # 0058BA98..0058BFF5 puts the points before the suffix
            # sorted by creation serial. A finishing partner still scans
            # Stand while the selected point completes its own timeline.
            for self.side, actor in enumerate(self.bodies):
                rows.append(dict(body=actor.frame()))
            for serial, (index, child) in enumerate(self.objects):
                if child is not None:
                    self.side = child.side_id
                    self.step(serial, index, child, rows[self.side])
            if self.removed:
                if self.cleanup:
                    self.retire()
                else:
                    self.removed.clear()
            row = rows[side]
            row["body"][7:] = [player.slot(i) for i in SLOTS]
            yield row
            if row["body"][10] == 0:
                return


def verify(key, old, control, actual, events, draws):
    _, variant, slot, right = key.split(".")
    side = int(slot)
    dash = variant == "2"
    where = 271 if dash else 190
    serial = 54 if dash else 1
    end = (374 if dash else 323) - 2 * side
    previous = old["rows"]
    current = actual["rows"]
    merge.check(old["reason"] == ("more than 64 props" if dash else None), "Unexpected earlier stop")
    merge.check(not actual["reason"] and not control["reason"] and len(current) == len(control["rows"]) == end,
                "Incomplete active timeline")
    merge.check(runner.encode(previous) == runner.encode(control["rows"][:len(previous)]),
                "Changed original seed-zero prefix")
    onset = 5 if dash else 11
    merge.check(runner.encode(previous[:onset]) == runner.encode(current[:onset])
                and previous[onset] != current[onset], "Unexpected first draw boundary")
    merge.check([where, side, serial, "End", "Fire_Loop_Temp", old["entry"]] in events,
                "Missing native retirement")
    child = f"12.{serial}"
    merge.check(current[where][child][0] == 2 and current[where][child][5] == 0
                and current[where + 1][child][:4] == [16, 1, 2, 1]
                and child not in current[where + 4] and current[-1]["body"][10] == 0,
                "Missing final attachment or completion")
    seed = 1
    for tick, actor, bound, before in draws:
        merge.check(0 <= tick < end and actor in (0, 1) and seed == before
                    and bound in (1, 3, 4, 5, 20, 40, 100, 360, 1000), "Unexpected native random draw")
        seed = (seed * 0x41C64E6D + 0x3039) & 0xFFFFFFFF
    merge.check(draws[0] == [onset, side, 5, 1], "Unexpected first native random draw")
    if dash and side:
        # The P2 trail precedes the opponent's Stand source. Its two
        # newborns take their own marker draws after those sources.
        order = [[actor, limit] for tick, actor, limit, state in draws if tick == 165]
        merge.check(order[:7] == [[1, 5], [1, 4], [1, 5], [1, 4], [0, 5], [0, 4], [1, 40]],
                    "Unexpected paired emission order")


def measure(scene, key, old):
    _, variant, side, right = key.split(".")
    scene.seed, scene.cleanup = 0, False
    control = capture(scene, int(side), int(right), int(variant))
    scene.seed, scene.cleanup = 1, True
    actual = capture(scene, int(side), int(right), int(variant))
    verify(key, old, control, actual, scene.events, scene.draws)
    return actual, control, dict(draws=scene.draws, retirement=scene.events, prefix=len(old["rows"]))


def combine(args, report):
    base = merge.read(args.combined)
    digest = runner.filia.digest
    merge.check(base["host"] == report["host"] and Path(base["baseline"]).resolve() == args.baseline.resolve()
                and base["validator"] == digest(Path(merge.__file__))
                and base["rider"] == digest(Path(rider.__file__))
                and base["paired"] == digest(Path(paired.__file__))
                and set(base["characters"]) == set(merge.CHARACTERS), "Unrelated earlier validation")
    earlier, final = [], []
    for name, entry in base["characters"].items():
        prior = entry["intro"]
        saved = merge.read(Path(prior["evidence"]))
        rows = saved["results"]
        merge.check(saved["host"] == report["host"] and saved["character"] == name
                    and saved["original"] == (prior["extended"] or prior["original"])
                    and all(prior[k] == v for k, v in merge.summary(rows).items()),
                    "Earlier result changed for " + name)
        earlier.extend(rows)
        if name == NAME:
            merge.check(not prior["extended"] and prior["original"] == report["baseline"],
                        "Overlapping Marie reference")
            merge.keyed(report["results"], [r["id"] for r in rows], NAME)
            rows = report["results"]
            gaps = ["Selected mirror entries only. Audio, rendering and automatic selection are outside these checks."]
            if any(r["status"] != "matched" for r in rows):
                gaps.append("See the paired stage report for first differences.")
            prior.update(**merge.summary(rows), extended=report["original"],
                         evidence=(args.out / "report.json").as_posix(), gaps=gaps)
        final.extend(rows)
    merge.check(all(base[k] == v for k, v in merge.summary(earlier).items())
                and len(final) == len(set(r["id"] for r in final)) == 220, "Incomplete combined evidence")
    base.update(merge.summary(final), stage=digest(Path(__file__)), prior_paired=digest(args.combined))
    (args.out / "combined.json").write_bytes(runner.encode(base))
    print("Combined", merge.summary(final))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "baseline", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--combined", type=Path, help="Prior validated paired Beowulf report")
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    args.fast = True
    args.dump = args.dump or args.build / ("skullgirls-foit-dump" + runner.EXT)
    for path in (args.baseline, args.combined):
        if path:
            merge.check(path.resolve() != args.out.resolve() and path.resolve() not in args.out.resolve().parents
                        and args.out.resolve() not in path.resolve().parents, "Use a separate output directory")
    binary = args.build / ("intro-moves-test" + runner.EXT)
    digest = runner.filia.digest(binary)
    sources = runner.dependencies(args, args.dump)
    for name in ("roster_intro_native", "roster_anchors", "roster_entities", "roster_umbrella_intro",
                 "roster_hunger", "roster_intro_points"):
        path = ROOT / "scripts" / (name + ".py")
        sources[path.name] = runner.filia.digest(path)
    comparator = runner.filia.digest(Path(merge.ordinary.__file__))
    bank, prior = merge.base_bank(args.baseline / NAME, NAME, sources, digest, comparator)
    saved = merge.keyed(prior["results"], bank, NAME)
    sources.update({Path(__file__).name: runner.filia.digest(Path(__file__)), "roster_intros.py": comparator})
    from roster_fast import FastRosterReference

    scene = Stage(FastRosterReference(args.exe, args.dump, args.data, args.modules))
    cases, controls, events = {}, {}, {}
    for key, old in bank.items():
        if old["entry"] in ("Intro_Walk_ForReal", "Intro_cMK_Dash_ForReal"):
            info, controls[key], events[key] = measure(scene, key, old)
            cases[key] = dict(old, **info)
            print(key, len(info["rows"]), "ticks", len(events[key]["draws"]), "draws", flush=True)
        else:
            cases[key] = old
    merge.check(len(events) == 8 and len(cases) == 16, "Missing Marie replay")
    normal = host(binary, args.data, NAME, cases, output=args.out)
    restored = host(binary, args.data, NAME, cases, True, args.out)
    rows = []
    for key in cases:
        row = compare(cases, key, normal[key], restored[key])
        if key in events:
            row.update(events[key])
        else:
            merge.check(compare(bank, key, normal[key], restored[key]) == saved[key],
                        "Unchanged control input changed")
        rows.append(row)
    merge.check(digest == runner.filia.digest(binary), "Host changed during replay")
    report = dict(character=NAME, host=digest, seed=1, sources=sources, results=rows,
                  baseline=prior["original"], control=runner.key(controls), original=runner.key(cases))
    for name, obj in (("controls", controls), ("native", cases)):
        (args.out / (name + ".z")).write_bytes(zlib.compress(json.dumps(obj, allow_nan=False).encode()))
    (args.out / "report.json").write_bytes(runner.encode(report))
    print(NAME, merge.summary(rows), flush=True)
    if args.combined:
        combine(args, report)
    return int(any(r["status"] != "matched" for r in rows))


if __name__ == "__main__":
    sys.exit(main())

