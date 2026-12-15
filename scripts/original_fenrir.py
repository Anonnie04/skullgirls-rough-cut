"""Check Filia's Fenrir capture, dive, slam and neutral recovery against x86.

Run the reference-moves test with --fenrir using the CLI below. The original
starts on the first successful bite. The key sequence, conditions leading to
the bite, camera bounds and pre-bite health are local fixture inputs. No
running game, rendering, audio or saved state is accessed.
"""

import argparse
from collections import namedtuple
from copy import copy
from itertools import product
import json
from pathlib import Path
import struct
import subprocess
from types import SimpleNamespace

from filia_reference import FiliaReference, UnsupportedTransition
from original_floor import bits, number
from original_flights import set_categories
from original_throw import ThrowRecords

Frame = namedtuple("Frame", "tick x y sign move record remaining selector initial scale "
                   "tx ty vy vx pose caught hurt stun right reaction index ticks hits damage "
                   "low high previous_x previous_y")


def name_hash(name):
    value = 0x1505
    for ch in name.upper().encode("ascii"):
        value = (value * 33 ^ ch) & 0xffffffff
    return value


class Neutral(ThrowRecords):
    """Original clocks and predicates for a released-button fixture."""

    def enter(self, index):
        super().enter(index)
        set_categories(self.native, self.actor, self.move["categories"])
        for slot, value in ((0x6F, 0), (0xA4, 1), (0xA5, 1)):
            self.set(slot, value)

    def run_record(self, record):
        frame = self.move["frames"][record]
        self.pushes = bool(frame["serialized_flags"] & 2)
        if frame["hit"] or frame["clear_hit"]:
            self.hit = frame["hit"]
        super().run_record(record)

    def apply(self, script):
        self.dispatch([e for e in script if e[4][0] in (1, 32, 0x41) and e[0] != 27])

    def records(self, x, y):
        self.set(5, int(y <= 0))
        self.set(0xA0, x)
        self.set(0xA1, y + self.native.floor)
        for _ in range(64):
            for link in self.move["transitions"]:
                cond = link["condition"]
                if link["target"] == self.current:
                    continue
                if any(s["directions"][0] < 8 or any(b != 10 for b in s["buttons"]) for s in cond["steps"]):
                    continue
                if self.matches(cond, buffered=True):
                    self.enter(link["target"])
                    break
            record = self.clock()
            if record >= len(self.move["frames"]):
                self.enter(self.move["successor"])
                record = self.clock()
            self.run_record(record)
            if not self.slot(0x3A):
                left, = struct.unpack("<i", self.native.cpu.mem_read(self.actor + 0x3A8, 4))
                return self.current, record + 1, left - 1
        raise ValueError(f"Nonterminating immediate records in {self.current}")

    def motion(self, row):
        native = self.native
        x, y = row.previous_x, row.previous_y
        native.put(native.entity + 0x425C, "4i", 940, native.floor, int(row.low), int(row.high))
        move, index, left = self.records(x, y)
        dx = self.slot(0x38) * (self.slot(0xA0) - x)
        dy = self.slot(0xA1) - (y + native.floor)
        self.x, self.y, vx, vy, _ = native.step(
            x, y, self.slot(0x9E), self.slot(0x9F), self.slot(0x8E), y <= 0,
            self.slot(0x36), self.slot(0x37), self.slot(0x3B), self.slot(0x38),
            (dx, dy), bounds=self.fighter["camera_bounds"])
        self.set(0x9E, vx)
        self.set(0x9F, vy)
        return [move, index, left, self.x, self.y, vy, vx * self.slot(0x38), self.pose]


class Bite(Neutral):
    def __init__(self, native, filia, target, first):
        super().__init__(native, filia, first.sign > 0)
        self.hits, self.damage = int(first.hits), int(first.damage)
        self.set(0xAF, first.initial)
        self.set(9, 1)
        self.enter(188)
        put = native.put
        put(self.actor + 0x2DC, "I", self.other)
        put(self.actor + 0x338, "I", self.other)
        put(self.other + 0x334, "I", self.actor)
        put(self.other + 0x2E8, "I", self.other + 0x1000)
        put(self.other + 0x1098, "f", target["initial"][0x26])
        for slot, value in ((0x0A, 1), (0x1B, 1), (0x53, first.scale), (0xA2, 1),
                            (0xA3, 1), (0xA4, 1), (0xA5, 1)):
            put(self.other + 4 * slot, "f", value)
        thrown = next(move for move in target["moves"] if move["name"] == "Throw_Stun")
        self.poses = thrown["frames"]
        set_categories(native, self.other, thrown["categories"])
        # Native 0044df20 selects the linked victim's one-based pose.
        clip = native.entity + 0x23000
        put(self.other + 0x810, "I", clip)
        put(clip, "I8xH", clip + 0x40, len(self.poses))
        for i, frame in enumerate(self.poses):
            ptr = clip + 0x800 + 32 * i
            put(clip + 0x40 + 4 * i, "I", ptr)
            put(ptr + 0x18, "H", frame["ticks"])
        # The C++ fixture checks that all participating attacker sprites
        # have a zero Victim offset. No victim point enters selector 0.
        self.sprite = native.entity + 0x22000
        put(self.sprite + 0x5C, "II", self.sprite + 0x80, self.sprite + 0x8C)
        put(self.sprite + 0x80, "Iii", name_hash("Victim"), 0, 0)
        self.x, self.y = first.x, first.y
        for actor, x, y, bounds in ((self.actor, first.x, first.y, filia["camera_bounds"]),
                                     (self.other, first.tx, first.ty, target["camera_bounds"])):
            put(actor + 0x2F4, "ffii", x, y + native.floor, int(x), int(y + native.floor))
            put(actor + 0x760, "4i", *bounds)
        self.catching = True

    def call(self, address, actor, *args):
        from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_ECX, UC_X86_REG_EAX
        native = self.native
        native.put(native.stack, "I" * (1 + len(args)), native.stop, *args)
        native.cpu.reg_write(UC_X86_REG_ESP, native.stack)
        native.cpu.reg_write(UC_X86_REG_ECX, actor)
        native.run(address, native.stop)
        return native.cpu.reg_read(UC_X86_REG_EAX)

    def run_record(self, record):
        super().run_record(record)
        # 004978c0 settles hits and damage independently, including on
        # immediate records. Skip the subsequent HUD and replay callbacks.
        self.hits += int(self.slot(0x73))
        amount = int(self.slot(0x74))
        if amount:
            self.damage += self.call(0x49DD80, self.other, amount, self.actor)
        self.set(0x73, 0)
        self.set(0x74, 0)

    def advance(self, row):
        from unicorn.x86_const import (UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_EBP, UC_X86_REG_XMM4)
        native = self.native
        native.put(native.entity + 0x425C, "4i", 940, native.floor, int(row.low), int(row.high))
        for _ in range(64):
            move, index, left = self.records(self.x, self.y)
            if not self.catching or self.move["frames"][index - 1]["hit"]:
                self.catching = False
                break
        else:
            raise ValueError("The bite has no catch descriptor")
        selector = self.slot(0x6F)
        if not selector or self.slot(0x72):
            raise ValueError("Unexpected Fenrir attachment")
        native.put(self.actor + 0x810, "I", self.definition + 0x40)
        native.put(self.definition + 0x1100 + (index - 1) * 64 + 4, "I", self.sprite)
        native.put(self.actor + 0x328, "ff", self.sign * (self.slot(0xA0) - self.x),
                   self.slot(0xA1) - (self.y + native.floor))
        native.cpu.reg_write(UC_X86_REG_ESI, self.actor)
        native.cpu.reg_write(UC_X86_REG_EBP, native.stack)
        native.cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x400)
        native.cpu.reg_write(UC_X86_REG_XMM4, 0)
        native.run(0x49BA6C, 0x49BB7D)
        self.set(0x6F, abs(selector))
        self.call(0x4978C0, self.actor, 1)
        self.released = selector < 0
        if self.released:
            self.call(0x497850, self.other, self.actor)
        self.call(0x49C7B0, self.actor)
        self.x, y = struct.unpack("<ff", native.cpu.mem_read(self.actor + 0x2F4, 8))
        self.y = number(bits(y - native.floor))
        tx, ty = struct.unpack("<ff", native.cpu.mem_read(self.other + 0x2F4, 8))
        pose, = struct.unpack("<i", native.cpu.mem_read(self.other + 0x3A4, 4))
        return [move, index, left, selector, self.x, self.y, tx, number(bits(ty - native.floor)),
                self.poses[pose]["sprites"][1], int(selector > 0), self.hits, self.damage]


def prepare(native):
    native.set_floor(64)
    put = native.put
    # FiliaReference has already installed the x86 thread-local state.
    put(0xC5EA4C, "I", native.entity + 0x4000)
    put(native.entity + 0x4174, "I", 7)
    for address, name in ((0xC6DEC4, "Victim"), (0xC5EFF8, "RespectMinScalingAtMaxUndizzy"),
                          (0xC5F030, "Lv3"), (0xC5F078, "Lv3IfFlag25"),
                          (0xC5EFF0, "Lv5"), (0xC5F004, "Lv5IfFlag25")):
        put(address, "I", name_hash(name))


class Recovery(Neutral):
    def __init__(self, owner, target, native=None):
        launch = {i: owner.other_slot(i) for i in (0x38, 0x5D, 0x9E, 0x9F, 0xB0)}
        super().__init__(native or owner.native, target, launch[0x38] > 0)
        for slot, value in launch.items():
            self.set(slot, value)
        # The point has already entered idle and run CreatePersistentObjects.
        self.native.put(self.actor + 0x2C4, "I", (1 << 10) | (1 << 20))
        self.enter(next(i for i, move in enumerate(target["moves"])
                        if move["name"] == "Throw_Stun_Exit_And_DeathVO_Check"))

    advance = Neutral.motion


def finish_fenrir(scene, first, second, tick, p1_inputs, p2_inputs, hits, blocks):
    """Continue a confirmed native bite in an otherwise neutral paired trial."""
    if first.current != 188 or first.spike or first.ball or second.spike or second.ball:
        raise UnsupportedTransition("unsupported participants for Fenrir capture")
    # Use the two empty projectile workspaces. Keep the original point state
    # intact, including pre-capture health and any previous scaling.
    native, recovery = copy(first.native), copy(second.native)
    native.entity += 0x20000
    recovery.entity += 0x20000
    cpu, viewport = native.cpu, first.viewport
    saved = {i: bytes(cpu.mem_read(i, 4)) for i in (0xC5EA4C, 0xC60314)}
    try:
        # _Trial.select executes through 0049a1ec. Re-translate the native
        # record clock with its earlier stop, or Unicorn can run past it.
        cpu.ctl_remove_cache(0x49A0C1, 0x49A1EC)
        prepare(native)
        seed = SimpleNamespace(x=first.x, y=first.y, tx=second.x, ty=second.y, sign=first.sign,
                               initial=first.slot(0xAF), scale=second.slot(0x53), hits=hits[0], damage=0)
        owner = Bite(native, first.fighter, second.fighter, seed)
        owner.set(0x19, 1)
        target = second
        # The confirmed catch stays installed through the hold. The freshly
        # installed strike on the dive has an independent contact history.
        consumed = first.hit
        for t in range(tick, len(p1_inputs)):
            if t != tick:
                if p1_inputs[t] or p2_inputs[t]:
                    raise UnsupportedTransition(f"input after Fenrir at tick {t}")
                viewport.pair(owner, target, False)
            native.put(0xC5EA4C, "I", native.entity + 0x4000)
            low, high = struct.unpack("<ii", cpu.mem_read(viewport.base + 0x264, 8))
            row = SimpleNamespace(low=low, high=high)
            if target is second:
                move, record, left, _, _, _, tx, ty, pose, *_ = owner.advance(row)
                if owner.released:
                    target = Recovery(owner, second.fighter, recovery)
                    target.set(0x19, 2)
                    owner.body = target.body = None
                else:
                    target.sign = int(owner.other_slot(0x38))
                    target.right = target.sign > 0
                    target.set(0x9E, owner.other_slot(0x9E))
                    target.set(0x9F, owner.other_slot(0x9F))
                target.x, target.y, target.pose = tx, ty, pose
            else:
                row.previous_x, row.previous_y = owner.x, owner.y
                move, record, left, *_ = owner.motion(row)
                row.previous_x, row.previous_y = target.x, target.y
                target.motion(row)
                scene.separate(owner, target)
            armed = first.eligible() if t == tick else owner.hit and owner.hit is not consumed
            yield dict(tick=t, move=move, record=record - 1, ticks_left=left,
                       x=owner.x, y=owner.y, pose=owner.pose, facing=int(owner.right),
                       vx=owner.sign * owner.slot(0x9E), vy=owner.slot(0x9F),
                       active=int(bool(owner.hit)), damage=owner.hit["damage"] if owner.hit else 0,
                       eligible=int(bool(armed and scene.boxes[owner.pose - 1][0])),
                       hits=owner.hits, blocked=blocks[0], stop=0, life=int(first.slot(0x40)),
                       spikes=0, spike_x=0, ball_x=0, ball_y=0,
                       p2_hits=hits[1], p2_blocked=blocks[1], p2_stop=0,
                       p2_life=int(second.slot(0x40)) - owner.damage, p2_pose=target.pose,
                       p2_x=target.x, p2_y=target.y, p2_facing=int(target.right),
                       p2_vx=target.slot(0x9E) * target.sign, p2_vy=target.slot(0x9F))
    finally:
        cpu.ctl_remove_cache(0x49A0C1, 0x49A1EC)
        for address, data in saved.items():
            cpu.mem_write(address, data)


def trials(lines):
    spacings = [(180, 0), (850, 0)] + [(850, wait) for wait in range(16, 26)]
    missing = set(product((0, 1), (0, 1), (1700, 3750), spacings))
    key = None
    for line in lines:
        mark, *values = line.split()
        if mark == "G" and key is None:
            side, right, width, gap, wait = map(int, values)
            key = side, right, width, (gap, wait)
            missing.remove(key)
            rows = []
        elif mark == "F" and key is not None:
            row = Frame(*(number(bits(float(x))) for x in values))
            if rows and row.tick != rows[-1].tick + 1:
                raise ValueError(f"Nonconsecutive Fenrir clock at {key}")
            rows.append(row)
        elif mark == "L" and key is not None:
            capture = int(values[5])
            if (bool(rows) != bool(capture) or
                    (rows and (not rows[0].caught or rows[-1].hurt >= 0 or rows[-1].caught))):
                raise ValueError(f"Incomplete Fenrir case at {key}")
            yield key, rows
            key = None
        else:
            raise ValueError(f"Unexpected Fenrir record {line}")
    if missing or key is not None:
        raise ValueError("Incomplete Fenrir grid")


def compare(reference, target, lines):
    native = reference.native
    prepare(native)
    errors = []
    cases = catches = attachments = releases = recovery = 0
    for key, rows in trials(lines):
        cases += 1
        if not rows:
            continue
        catches += 1
        actor = Bite(native, reference.fighter, target, rows[0])
        for row in rows:
            if isinstance(actor, Bite):
                expected = actor.advance(row)
                actual = [row.move, row.record, row.remaining, row.selector, row.x, row.y, row.tx, row.ty,
                          row.pose, row.caught, row.hits, row.damage]
                attachments += 1
                if actor.released:
                    releases += 1
                    actor = Recovery(actor, target)
                    expected.extend([actor.slot(0x9F), actor.slot(0x9E) * actor.sign, actor.current])
                    actual.extend([row.vy, row.vx, row.reaction])
            else:
                expected = actor.advance(row)
                actual = [row.reaction, row.index, row.ticks, row.tx, row.ty, row.vy, row.vx, row.pose]
                recovery += 1
            if expected != actual:
                errors.append(dict(case=key, tick=int(row.tick), native=expected, actual=actual))
        if actor.move["name"] != "Stand":
            raise ValueError(f"Recovery ended before neutral control at {key}")
    if catches != 72 or releases != catches:
        raise ValueError("Incomplete catch and release coverage")
    return dict(cases=cases, captures=catches, attachment_ticks=attachments, releases=releases,
                recovery_ticks=recovery, mismatch_count=len(errors), mismatches=errors[:10])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--exe", type=Path, required=True)
    cli.add_argument("--dump", type=Path, required=True)
    cli.add_argument("--data", type=Path, required=True)
    cli.add_argument("--module-dir", type=Path)
    cli.add_argument("--report", type=Path)
    source = cli.add_mutually_exclusive_group(required=True)
    source.add_argument("--runner", type=Path, help="reference-moves-test executable")
    source.add_argument("--trace", type=Path, help="previous --fenrir output")
    args = cli.parse_args()
    reference = FiliaReference(args.exe, args.dump, args.data, args.module_dir)
    target = json.loads(subprocess.check_output([args.dump, args.data, "robofortune"], timeout=120))
    if args.runner:
        text = subprocess.check_output([args.runner, args.data, "--fenrir"], text=True, timeout=180)
    else:
        text = args.trace.read_text(encoding="utf-8-sig")
    result = compare(reference, target, text.splitlines())
    report = json.dumps(result, indent=2)
    print(report)
    if args.report:
        args.report.write_text(report + "\n", encoding="utf-8")
    return int(result["mismatch_count"] != 0)


if __name__ == "__main__":
    raise SystemExit(main())
