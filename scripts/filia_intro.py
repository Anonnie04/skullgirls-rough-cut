"""Compare Filia's held pre-round choices, authored clips and child objects."""

import argparse
from copy import copy
import json
from pathlib import Path
import struct
import subprocess
import sys

from filia_inventory import generate_scenarios
from filia_reference import FiliaReference, SUPPORTED, _Trial
from original_floor import AirRecords


ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("tick", "move", "record", "ticks_left", "pose", "facing", "x", "y", "scale",
          "choice_roll", "extra_idle", "hat_roll", "signal", "child")
PROP = ("child_record", "child_left", "child_pose", "child_scale", "child_x", "child_y", "child_vx")


class IntroChild(AirRecords):
    """Run the selected child's own clock, scripts and motion in Unicorn."""

    def __init__(self, body, spawn):
        self.index = spawn["child"]
        if self.index not in (10, 11):
            raise ValueError("Unexpected Filia intro child")
        native = copy(body.native)
        native.entity += 0x20000
        self.x = int(body.x) + body.sign * spawn["x"]
        self.y = int(body.y + native.floor) - spawn["y"] - native.floor
        super().__init__(native, body.fighter["children"][self.index], body.right, 0, self.x, self.y, 0, 0)
        self.support = int(self.y <= 0)
        self.set(0x19, body.slot(0x19))
        self.enter(0)
        native.put(self.actor + 0x2D4, "I", body.actor)
        native.put(self.actor + 0x2E4, "I", body.actor)
        native.put(self.actor + 0x2EC, "I", self.definition)
        self.dispatch(spawn["script"])

    def tick(self):
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_EDI, UC_X86_REG_ESP
        native, cpu = self.native, self.native.cpu
        world_y = self.y + native.floor
        native.put(self.actor + 0x2F4, "ffii", self.x, world_y, int(self.x), int(world_y))
        native.put(self.actor + 0x328, "ff", 0, 0)
        for _ in range(64):
            cpu.reg_write(UC_X86_REG_EDI, self.actor)
            cpu.reg_write(UC_X86_REG_ECX, self.definition)
            native.run(0x49A0C1, 0x49A1EC)
            record, left = struct.unpack("<ii", cpu.mem_read(self.actor + 0x3A4, 8))
            frame = self.move["frames"][record]
            if frame["destroy"]:
                return None
            if frame["variants"] or frame["spawns"] or self.move.get("tick"):
                raise ValueError("Unexpected conditional child animation")
            self.set(0x3A, 0)
            self.set(0xA0, self.x)
            self.set(0xA1, world_y)
            self.pose = frame["sprites"][1] or self.pose
            self.dispatch(self.move["script"])
            self.dispatch(frame["script"])
            native.put(native.stack, "I", native.stop)
            cpu.reg_write(UC_X86_REG_ECX, self.actor)
            cpu.reg_write(UC_X86_REG_ESP, native.stack)
            native.run(0x4984B0, native.stop)
            if not self.slot(0x3A):
                break
        else:
            raise ValueError("Nonterminating child marker loop")
        self.x, self.y, vx, vy, self.support = native.step(
            self.x, self.y, self.slot(0x9E), self.slot(0x9F), self.slot(0x8E), self.support,
            self.slot(0x36), self.slot(0x37), self.slot(0x3B), self.sign,
            (self.slot(0xCA), self.slot(0xCB)), collide=bool(self.slot(0xA2)))
        self.set(0x9E, vx)
        self.set(0x9F, vy)
        return (record, left - 1, self.pose, self.slot(0xA4), self.x, self.y, self.sign * vx)


class IntroBody(_Trial):
    def __init__(self, ref, right, side, seed):
        native = ref.native
        native.set_floor(64)
        super().__init__(native, ref.tables, ref.fighter, right, 1500 if right else 2250, 780)
        self.child = None
        self.pose = 1
        self.current = 516
        self.move = self.tables.moves[self.current]
        self.set(0x19, side + 1)
        self.set(0x27, self.current)
        self.set(0x87, 1)
        native.put(self.actor + 0x2EC, "I", self.tables.prepare(self.current))
        native.put(0xC5EFE4, "I", seed)
        self.scene = native.entity + 0xA0000
        native.cpu.mem_write(self.scene, bytes(0x3000))
        native.put(self.scene + 0x1D4 + 12 * side, "I", self.actor)

    def apply_frame(self, frame, *, variant=False):
        for spawn in frame["spawns"]:
            if self.child is not None:
                raise ValueError("Overlapping intro children")
            self.child = IntroChild(self, spawn)
        if frame["spawns"]:
            frame = dict(frame, spawns=[])
        if not variant and frame["sprites"][1] == 1:
            self.pose = 1
        super().apply_frame(frame, variant=variant)

    def trace(self, buttons):
        from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_EAX, UC_X86_REG_XMM4, UC_X86_REG_XMM5
        native, cpu = self.native, self.native.cpu
        for tick in range(512):
            # Feed the pre-round clock to the original team and active-slot
            # checks. They decide when the entry can leave its waiting pose.
            native.put(self.scene + 0x308, "f", tick)
            cpu.reg_write(UC_X86_REG_EDI, self.scene)
            cpu.reg_write(UC_X86_REG_EAX, 1)
            cpu.reg_write(UC_X86_REG_XMM4, 0)
            cpu.reg_write(UC_X86_REG_XMM5, 0x3F800000)
            native.run(0x59C622, 0x59C761)
            row = self.advance(buttons[tick] if tick < len(buttons) else 0)
            extra = self.child.tick() if self.child else None
            if extra is None:
                self.child = None
            values = (tick, self.current, row["record"], row["ticks_left"], self.pose, int(self.right),
                      self.x, self.y, self.slot(0xA4), self.slot(0xA8), self.slot(0xA9),
                      self.slot(0xB0), self.slot(0x87), self.child.index if self.child else -1)
            yield dict(zip(FIELDS + (PROP if extra else ()), values + (extra or ()), strict=True))
            if self.slot(0x87) == 0:
                if self.current != 20 or self.child:
                    raise ValueError("Intro ended without a clean handoff")
                return
        raise ValueError("No original intro completion signal")


def cases(ref, seeds):
    for case in generate_scenarios(ref.fighter, include_context=True):
        if case["category"] != "intro":
            continue
        for side in (0, 1):
            for seed in seeds:
                name = f"{case['id']}.p{side + 1}.{seed}"
                yield (name, side, int(case["facing_right"]), seed,
                       [a for a, _ in case["frames"]], case["expected_move"])


def compare(ref, runner, data, trials):
    commands = "".join(" ".join(map(str, (name, side, right, seed, len(keys), *keys))) + "\n"
                       for name, side, right, seed, keys, _ in trials)
    output = subprocess.check_output([runner, data], input=commands, text=True, timeout=120)
    traces = {name: [] for name, *_ in trials}
    for line in output.splitlines():
        parts = line.split()
        if len(parts) not in (len(FIELDS) + 1, len(FIELDS) + len(PROP) + 1) or parts[0] not in traces:
            raise ValueError("Invalid intro trace record")
        fields = FIELDS if len(parts) == len(FIELDS) + 1 else FIELDS + PROP
        row = dict(zip(fields, map(float, parts[1:]), strict=True))
        trace = traces[parts[0]]
        if row["tick"] != len(trace) or (row["child"] >= 0) != ("child_pose" in row):
            raise ValueError(f"Invalid clock or child data for {parts[0]}")
        trace.append(row)
    results = []
    for name, side, right, seed, keys, desired in trials:
        body = IntroBody(ref, right, side, seed)
        host = traces[name]
        first = None
        moves = set()
        children = 0
        for tick, expected in enumerate(body.trace(keys)):
            moves.add(expected["move"])
            children += int(expected["child"] >= 0)
            actual = host[tick] if tick < len(host) else {}
            if expected != actual and first is None:
                first = {"tick": tick, "different": {k: [v, actual.get(k)] for k, v in expected.items()
                                                       if v != actual.get(k)}}
        if desired not in moves or desired + 1 not in moves:
            raise ValueError(f"Original did not select the requested intro in {name}")
        if len(host) != tick + 1 and first is None:
            first = {"tick": tick + 1, "different": {"length": [tick + 1, len(host)]}}
        results.append(dict(id=name, ticks=tick + 1, host_ticks=len(host), child_ticks=children, first=first))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--build", type=Path, default=ROOT / "build/filia-parity")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--seed", action="append", type=int)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    seeds = args.seed or [0]
    if any(not 0 <= seed <= 0xFFFFFFFF for seed in seeds) or len(set(seeds)) != len(seeds):
        parser.error("Seeds must be unique unsigned 32-bit integers")
    ext = ".exe" if sys.platform == "win32" else ""
    ref = FiliaReference(args.exe, args.build / ("skullgirls-foit-dump" + ext), args.data, args.modules)
    trials = list(cases(ref, seeds))
    if len(trials) != 12 * len(seeds):
        raise ValueError("Expected three intros in each direction on both teams")
    intro_only = set(range(516, 529)) - SUPPORTED
    try:
        SUPPORTED.update(intro_only)
        results = compare(ref, args.build / ("filia-intro-trace" + ext), args.data, trials)
    finally:
        SUPPORTED.difference_update(intro_only)
    errors = [r for r in results if r["first"]]
    if args.report:
        args.report.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"{len(results)} intro cases, {sum(r['ticks'] for r in results)} body ticks, "
          f"{sum(r['child_ticks'] for r in results)} child ticks, {len(errors)} different")
    for error in errors:
        print(error["id"], error["first"])
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
