"""Compare Filia's tag, assist and Stunt Double inputs against native team selectors."""

import argparse
from copy import copy
import json
from pathlib import Path
import struct
import subprocess
import sys

from filia_inventory import ROOT, generate_scenarios
from filia_reference import FiliaReference, SUPPORTED, _Trial, _Viewport


class TeamActions:
    """One input history for the outgoing point or one offscreen teammate."""

    def configure(self, slot, blocked, source, player=1):
        self.slot_number = slot
        self.current = source
        self.move = self.tables.moves[self.current]
        self.set(0x27, self.current)
        self.native.put(self.actor + 0x2EC, "I", self.tables.prepare(self.current))
        self.path = []
        # Operand 0x19 follows the opponent pointer twice to the active
        # teammate. A reserve's blockstun and meter are separate fields.
        self.point = self.actor + 0x6000 if slot else self.actor
        if slot:
            self.native.cpu.mem_write(self.point, bytes(0x1000))
            self.native.put(self.actor + 0x2000 + 0x2D8, "I", self.point)
        for address in {self.actor, self.point}:
            active = address == self.point
            for key, value in (
                    (0x19, player), (0x1A, 0 if active else slot), (0x1B, int(active)),
                    (0x1C, 1), (0x22, 1), (0x21, self.sign), (0x26, 0),
                    (0x35, 20 if blocked and active else 0), (0x3C, int(blocked and active)),
                    (0x40, 15500), (0x41, 15500), (0x42, 500 if active else 0),
                    (0xA0, self.x), (0xA1, 64)):
                self.native.put(address + 4 * key, "f", value)

    def select(self):
        record = super().select()
        self.path.append(self.current)
        return record

    def command(self, tick, action):
        meter, = struct.unpack("<f", self.native.cpu.mem_read(self.point + 4 * 0x42, 4))
        slot = self.slot_number or int(self.slot(0x93))
        return dict(tick=tick, action=action, slot=slot, meter=meter, tag_frames=[])


class TeamActor(TeamActions, _Trial):
    def __init__(self, ref, right, slot, blocked, x, gap):
        super().__init__(ref.native, ref.tables, ref.fighter, right, x, gap, paired=True)
        self.configure(slot, blocked, 467 if slot else 20)


def native_command(ref, case):
    # Test both reserves independently. A candidate such as 472 is not a
    # successful call unless the slot checks also reach Assist_Called (461).
    right = case["facing_right"]
    blocked = case["primary_target"] == 477
    keys = [a for a, _ in case["frames"]]
    x = 1500 if right else 2250
    gap = case["gap"]
    actions = []
    if case["source"] == 20:
        # Let both real point bodies settle before the tag. The outgoing
        # tag's records all disable further body separation.
        idle = next(i for i, mask in enumerate(keys) if mask)
        before = list(ref.run(keys[:idle], right=right, x=x, gap=gap, p2_inputs=[0] * idle))[-1]
        actor = TeamActor(ref, right, 0, False, before["x"], abs(before["p2_x"] - before["x"]))
        dummy = copy(actor)
        dummy.actor = actor.actor + 0x2000
        dummy.x, dummy.right = actor.enemy_x, not right
        viewport = _Viewport(actor)
        for tick in range(idle, len(keys)):
            viewport.pair(actor, dummy, tick == idle)
            actor.path.clear()
            actor.advance(keys[tick])
            if actor.current in (437, 438):
                actions.append((actor.command(tick, "tag"), actor.path.copy()))
            if actor.current == 441:
                break
            if actions:
                actions[0][0]["tag_frames"].append([actor.pose, actor.x])
        else:
            raise ValueError(f"Outgoing tag did not leave its startup for {case['id']}")
    else:
        for slot in (1, 2):
            actor = TeamActor(ref, right, slot, blocked, x, gap)
            for tick, mask in enumerate(keys[:7]):
                actor.path.clear()
                actor.begin()
                actor.sample(mask)
                actor.animate()
                if actor.current in (461, 477):
                    action = "assist" if actor.current == 461 else "stunt"
                    actions.append((actor.command(tick, action), actor.path.copy()))
                    break
    if len(actions) != 1 or case["primary_target"] not in actions[0][1]:
        raise ValueError(f"Expected one successful native selection for {case['id']}, got {actions}")
    return actions[0]


def host_commands(binary, data, cases):
    lines = []
    for case in cases:
        length = 40 if case["source"] == 20 else 7
        masks = [a for a, _ in case["frames"][:length]]
        fields = [case["id"], int(case["facing_right"]), int(case["primary_target"] == 477), length, *masks]
        lines.append(" ".join(map(str, fields)) + "\n")
    output = subprocess.check_output([binary, data, "--team"], input="".join(lines), text=True, timeout=120)
    commands = {}
    for case, line in zip(cases, output.splitlines(), strict=True):
        name, tick, action, slot, meter, *values = line.split()
        if name != case["id"] or name in commands or len(values) % 2:
            raise ValueError(f"Invalid team result for {name}")
        frames = [[int(pose), float(x)] for pose, x in zip(values[::2], values[1::2], strict=True)]
        commands[name] = dict(tick=int(tick), action=action, slot=int(slot), meter=float(meter), tag_frames=frames)
    return commands


def first_difference(expected, actual):
    for key in ("tick", "action", "slot", "meter"):
        if expected[key] != actual[key]:
            return {key: [expected[key], actual[key]]}
    a, b = expected["tag_frames"], actual["tag_frames"]
    for tick, (first, second) in enumerate(zip(a, b)):
        if first != second:
            return dict(tick=tick + expected["tick"], pose_x=[first, second])
    if len(a) != len(b):
        return {"tag_length": [len(a), len(b)]}
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--build", type=Path, default=ROOT / "build/filia-parity")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    suffix = ".exe" if sys.platform == "win32" else ""
    ref = FiliaReference(args.exe, args.build / ("skullgirls-foit-dump" + suffix), args.data, args.modules)
    ref.native.set_floor(64)
    cases = [c for c in generate_scenarios(ref.fighter, include_context=True)
             if c["category"] == "team" and c["primary_target"] in (459, 460, 470, 471, 472, 477)]
    if len(cases) != 32:
        raise ValueError("Expected all bilateral assist, Stunt Double and tag commands")
    host = host_commands(args.build / ("filia-trace" + suffix), args.data, cases)
    results = []
    extra = {437, 438, 439, 441, 459, 460, 461, 467, 468, 470, 471, 472, 473, 474, 475, 477} - SUPPORTED
    try:
        SUPPORTED.update(extra)
        for case in cases:
            expected, path = native_command(ref, case)
            actual = host[case["id"]]
            first = first_difference(expected, actual)
            results.append(dict(id=case["id"], status="different" if first else "matched",
                                expected_move=case["primary_target"], selected_path=path,
                                reference=expected, actual=actual, first=first))
    finally:
        SUPPORTED.difference_update(extra)
    errors = [r for r in results if r["first"]]
    frames = sum(len(r["reference"]["tag_frames"]) for r in results)
    report = dict(cases=len(results), matched=len(results) - len(errors), different=len(errors),
                  tag_frames=frames, results=results)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"{report['matched']}/{len(results)} team cases matched, {frames} tag startup frames checked")
    for entry in errors[:8]:
        print(entry["id"], entry["first"])
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
