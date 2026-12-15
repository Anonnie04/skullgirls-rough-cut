"""Offline Filia flat-stage reference for movement, attacks and contact.

The input is a sequence of practice key masks. The reference never consumes
a trace from the game under test. Only the static FOIT tables come through
the project's decoder. The executable runs in Unicorn, with no game process.
"""

from copy import copy
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

from original_commands import install_condition
from original_floor import AirRecords, OriginalFloor
from original_camera import OriginalCamera


EXE_SHA256 = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"
FOIT_SHA256 = "2fd9bd524ca89732776575eea2d2ea6db16280a1404224d6e6c77cc65237bb20"

SUPPORTED = {
    *range(169), *range(170, 189), 191,
    *range(192, 271), *range(272, 290), *range(322, 328),
    *range(336, 341), *range(342, 437),
}


class UnsupportedTransition(RuntimeError):
    """The input leaves the modeled part of the game. Stop before this tick."""


class _Engine(OriginalFloor):
    def run(self, start, end):
        # The longest contiguous hit reactions exceed OriginalFloor's
        # 10,000-instruction ceiling. Check the return PC even on timeout.
        from unicorn.x86_const import UC_X86_REG_EIP
        self.cpu.emu_start(start, end, count=250000)
        if self.cpu.reg_read(UC_X86_REG_EIP) != end:
            raise RuntimeError(f"Original routine at {start:#x} did not return")


class _Tables:
    """Pack original pointer tables into a private, unmapped-by-the-game arena."""

    stand = 20
    throw_stun = 336
    supported = SUPPORTED

    def __init__(self, native, moves, boxes, *, arena=0x2100000):
        self.native = native
        self.moves = moves
        self.boxes = boxes
        self.cursor = arena
        self.limit = self.cursor + 0x1000000
        native.cpu.mem_map(self.cursor, self.limit - self.cursor)
        self.index = self.allocate(4 + 4 * len(moves))
        self.definitions = [self.allocate(0x40) for _ in moves]
        self.indices = {address: i for i, address in enumerate(self.definitions)}
        native.put(self.index, f"{1 + len(moves)}I", self.index + 4, *self.definitions)
        self.ready = set()
        for i, move in enumerate(moves):
            if move["index"] != i:
                raise ValueError(f"Unordered move table at {i}")
            tags = move["categories"]
            start = self.allocate(4 * len(tags))
            end = start + len(tags) * 4
            definition = self.definitions[i]
            native.put(definition, "H", i)
            native.put(definition + 0x20, "3I", start, end, end)
            if tags:
                native.put(start, f"{len(tags)}I", *tags)
            # Even an unsupported target must be enterable by the native
            # selector. Its scripts are never run and no frame is reported.
            frames = move["frames"]
            clip = self.allocate(0x10)
            records = self.allocate(4 * len(frames))
            native.put(definition + 0xC, "2I", self.definitions[move["successor"]], clip)
            native.put(clip, "I8xH", records, len(frames))
            for j, frame in enumerate(frames):
                address = self.allocate(0x20)
                native.put(records + j * 4, "I", address)
                native.put(address + 0x18, "H", frame["ticks"])
                if frame["hit"]:
                    # The clock sets its fresh-hit latch if the native frame
                    # has a non-null hit pointer at payload offset zero.
                    native.put(address + 0x10, "I", address + 0x14)
                    native.put(address + 0x14, "I", address)

    def allocate(self, size):
        address = self.cursor
        self.cursor += (size + 3) & ~3
        if self.cursor > self.limit:
            raise ValueError("Exceeded original move table arena")
        return address

    def prepare(self, index):
        move = self.moves[index]
        if index not in self.supported:
            raise UnsupportedTransition(f"unsupported move {index} ({move['name']})")
        definition = self.definitions[index]
        if index in self.ready:
            return definition
        native = self.native
        transitions, frames = move["transitions"], move["frames"]
        if len(transitions) > 256 or not frames:
            raise ValueError(f"Unexpected move layout {index}")
        targets = self.allocate(4 * len(transitions))
        links = self.allocate(4 * len(transitions))
        for i, link in enumerate(transitions):
            node = self.allocate(1024)
            install_condition(native.cpu, node, link["condition"], buffered=True)
            native.put(links + 4 * i, "I", node)
            native.put(targets + 4 * i, "I", self.definitions[link["target"]])
        native.put(definition + 2, "H2I", len(transitions), targets, links)
        self.ready.add(index)
        return definition


class _Viewport(OriginalCamera):
    """Use the original flat-stage viewport, without any captured rider."""

    def __init__(self, point):
        native = point.native
        if native.floor != 64:
            raise UnsupportedTransition("projectile camera requires floor 64")
        self.cpu, self.stack, self.put = native.cpu, native.stack, native.put
        self.base = 0x2090000
        self.bodies = self.base + 0x5000, self.base + 0x7000
        self.rider = self.base + 0xB000
        self.cpu.mem_write(self.base, bytes(0x10000))
        self.put(self.base + 0x238C, "I", 0x2006000)
        self.put(self.base + 0x508, "I", self.bodies[0])
        self.put(self.base + 0x510, "I", self.bodies[1])
        self.put(self.base + 0x1D4, "2I", *self.bodies)
        for address, label in ((0xC5F0B8, "ThrowCamSlotsAsCameraOffset"), (0xC5F03C, "CapYPosForCamera"),
                               (0xC6DF74, "CameraIgnore"), (0xC6E194, "IgnoreThrowCameraRules")):
            self.put(address, "I", self.hash(label))

    def pair(self, first, second, snap):
        self.put(0xC5EA4C, "I", self.base)
        for side, point in enumerate((first, second)):
            self.actor(self.bodies[side], side, point.x, point.y, point.right, point.fighter["camera_bounds"])
            self.put(self.bodies[side] + 0x3A4, "I", 0)
        owner, target = self.bodies
        for actor in self.bodies:
            self.put(actor + 0x338, "I", 0)
        if getattr(second, "holding", None):
            owner, target = target, owner
            first, second = second, first
        if getattr(first, "holding", None):
            # 0057f150 tracks the attachment relative to the thrower's
            # center via 00497000, including a Hips anchor for air throws.
            self.put(owner + 0x338, "I", target)
            self.put(target + 0x334, "I", owner)
            self.put(owner + 0x1C8, "f", first.slot(0x72))
            self.put(owner + 0x1D4, "ff", first.slot(0x75), first.slot(0x76))
            self.put(target + 0x290, "ff", second.slot(0xA4), second.slot(0xA5))
            self.put(target + 0x2EC, "I", second.tables.definitions[second.current])
            self.put(target + 0x3A4, "i", first.holding.record)
            if owner == self.bodies[1]:
                first, second = second, first
        self.update(snap)
        for side, point in enumerate((first, second)):
            point.set(0x0D, self.edge(self.bodies[side]))

    def edge(self, actor):
        # Keep the endpoint identical to the pushback pass. The synthetic
        # camera actors themselves never contain a pending push force.
        from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_ESI, UC_X86_REG_ESP
        self.cpu.reg_write(UC_X86_REG_EBP, self.stack)
        self.cpu.reg_write(UC_X86_REG_ESP, self.stack - 0x400)
        self.cpu.reg_write(UC_X86_REG_ESI, actor)
        self.run(0x49BC5C, 0x49BFC9)
        return self.get(actor + 0x34, "f")[0]

    def sample(self, owner, child, snap):
        scene = self.cpu.mem_read(0xC5EA4C, 4)
        self.put(0xC5EA4C, "I", self.base)
        try:
            bounds = owner.fighter["camera_bounds"]
            self.actor(self.bodies[0], 0, owner.x, owner.y, owner.right, bounds)
            self.actor(self.bodies[1], 1, owner.enemy_x, 0, not owner.right, bounds)
            self.update(snap)
            self.actor(self.rider, 0, child.x, child.y, child.right, child.fighter["camera_bounds"])
            return self.edge(self.rider)
        finally:
            self.cpu.mem_write(0xC5EA4C, bytes(scene))


class _Projectile(AirRecords):
    """A stationary Ringlet or moving Tricobezoar sharing its owner's flags."""

    def __init__(self, parent, spawn):
        # Separate record clock, condition scratch, and script registers.
        native = copy(parent.native)
        native.entity += 0x20000
        x = int(parent.x) + parent.sign * spawn["x"]
        y = int(parent.y + native.floor) - spawn["y"] - native.floor
        if not parent.paired and abs(x - parent.enemy_x) < 250:
            raise UnsupportedTransition("projectile can reach the dummy")
        self.child = spawn["child"]
        super().__init__(native, parent.fighter["children"][self.child], parent.right, 0, x, y, 0, 0)
        self.x, self.y, self.parent = x, y, parent
        self.viewport = None
        if self.child == 3:
            self.viewport = parent.viewport if parent.paired else _Viewport(parent)
        self.hit = None
        self.connected = False
        self.fresh = True
        self.suppressed = False
        self.set(0x19, parent.slot(0x19))
        self.set(0x1B, 0)
        native.put(self.actor + 0x2D0, "B", 1)
        native.put(self.actor + 0x2D4, "I", parent.actor)
        native.cpu.mem_write(self.actor + 0x2D8, bytes(native.cpu.mem_read(parent.actor + 0x2D8, 4)))
        native.put(self.actor + 0x2E4, "I", parent.actor)
        self.enter(0)
        native.put(self.actor + 0x2EC, "I", self.definition)
        index = self.actor + 0xA00
        native.put(self.actor + 0x1400 + 0x2EC, "I", index)
        native.put(index, "II", index + 4, self.definition)
        self.dispatch(spawn["script"])

    def clock(self):
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_EDI
        cpu = self.native.cpu
        record, left = struct.unpack("<ii", cpu.mem_read(self.actor + 0x3A4, 8))
        if left <= 1 and record + 1 == len(self.move["frames"]):
            self.enter(self.move["successor"])
        cpu.reg_write(UC_X86_REG_EDI, self.actor)
        cpu.reg_write(UC_X86_REG_ECX, self.definition)
        self.native.run(0x49A0C1, 0x49A1EC)
        return struct.unpack("<i", cpu.mem_read(self.actor + 0x3A4, 4))[0]

    def tick(self):
        if self.suppressed:
            return True
        self.set(0xA0, self.x)
        self.set(0xA1, self.y + self.native.floor)
        for _ in range(64):
            record = self.clock()
            frame = self.move["frames"][record]
            if frame["destroy"]:
                return False
            self.set(0x3A, 0)
            if frame["sprites"][1] > 1:
                self.pose = frame["sprites"][1]
            if frame["clear_hit"]:
                self.hit = None
            if frame["hit"]:
                self.hit = frame["hit"]
            self.dispatch(self.move["script"])
            self.dispatch(frame["script"])
            for variant in frame["variants"]:
                if self.matches(variant["condition"]):
                    if variant["hit"]:
                        self.hit = variant["hit"]
                    self.dispatch(variant["script"])
            tick = self.move.get("tick")
            if tick:
                if self.matches(tick["condition"]):
                    if tick["frame"]["hit"]:
                        self.hit = tick["frame"]["hit"]
                    self.dispatch(tick["frame"]["script"])
                for variant in tick["frame"]["variants"]:
                    if self.matches(variant["condition"]):
                        if variant["destroy"]:
                            return False
                        self.dispatch(variant["script"])
            if self.slot(0x3A) == 0:
                if self.viewport:
                    if self.parent.paired:
                        self.viewport.actor(self.viewport.rider, 0, self.x, self.y, self.right, self.fighter["camera_bounds"])
                        self.set(0x0D, self.viewport.edge(self.viewport.rider))
                    else:
                        self.set(0x0D, self.viewport.sample(self.parent, self, self.fresh))
                    self.fresh = False
                    delta = (self.sign * (self.slot(0xA0) - self.x),
                             self.slot(0xA1) - (self.y + self.native.floor))
                    self.x, self.y, vx, vy, _ = self.native.step(
                        self.x, self.y, self.slot(0x9E), self.slot(0x9F), 0, False,
                        self.slot(0x36), self.slot(0x37), self.slot(0x3B), self.sign, delta, collide=False)
                    self.set(0x9E, vx)
                    self.set(0x9F, vy)
                return True
        raise RuntimeError("Nonterminating projectile marker loop")


class _Trial(AirRecords):
    def __init__(self, native, tables, fighter, right, x, gap, paired=False):
        super().__init__(native, fighter, right, 0, x, 0, 0, 0)
        self.tables = tables
        self.current = tables.stand
        self.stamp = 0
        self.move = tables.moves[self.current]
        self.hit = None
        self.spike = None
        self.ball = None
        self.paired = paired
        self.holding = None
        self.pending = (0, 0)
        self.incoming = None
        self.threat = False
        self.pushes = True
        self.x, self.y = x, 0
        self.support = 1
        self.last_keys = 0
        self.samples = bytearray(self.neutral * 64)
        self.pose = 2
        self.enemy_x = x + gap * self.sign
        if not 0 <= self.enemy_x <= 3750 or (gap < 375 and not paired):
            raise UnsupportedTransition("dummy outside the flat-stage whiff fixture")
        actor = self.actor
        enemy = actor + 0x2000
        definition = actor + 0x1400
        flags = actor + 0x800
        sentinel = actor + 0x900
        # Empty category overrides and scene state, a stationary grounded dummy.
        native.put(0xC60314, "I", sentinel)
        native.put(sentinel, "IIIxB", sentinel, sentinel, sentinel, 1)
        native.put(0xC5EA4C, "I", native.entity + 0x11000)
        native.put(definition + 0x2EC, "I", tables.index)
        if paired:
            native.put(definition + 0x2FC, "I", tables.prepare(tables.throw_stun))
            native.put(definition + 0x360, "4i", *fighter["camera_bounds"])
        # Team number stays fixed when the facing is reversed. Stand and
        # Crouch insert two pauses for side one against the same character.
        for side, body in enumerate((actor, enemy), start=1):
            native.put(body + 0x64, "f", side)
            native.put(body + 0xBC, "I", OriginalCamera.hash(fighter["entity_name"]))
            native.put(body + 0x2D0, "B", 1)
            native.put(body + 0x330, "I", definition)
            native.put(body + 0x2EC, "I", tables.prepare(self.current))
            native.put(body + 0x9C, "f", self.current)
        native.put(enemy + 0x2FC, "ii", int(self.enemy_x), native.floor)
        native.put(enemy + 0x100, "2f", 15500, 15500)
        native.put(enemy + 0x6C, "f", 1)
        native.put(actor + 0x394, "I", flags)
        native.put(actor + 0x3A4, "ii", -1, 0)
        native.put(actor + 0x3B4, "4I", self.inputs, self.inputs + len(self.samples),
                   self.inputs + len(self.samples), 63)
        # Both reserve entries are absent. The roster scan publishes -1,
        # which sends a snapped solo fighter through the wallbounce branch.
        for slot, value in ((5, 1), (0x14, gap), (0x1B, 1), (0x1C, -1), (0x22, -1),
                            (0x3E, 2), (0x42, 500), (0x7E, 0)):
            self.set(slot, value)

    def seed_recovery(self, source):
        # These isolated fixtures begin at a specific recovery dispatcher.
        # Input acceptance and the following timeline still run in x86.
        self.current = source
        self.move = self.tables.moves[source]
        self.native.put(self.actor + 0x2EC, "I", self.tables.prepare(source))
        self.set(0x27, source)
        if source in (209, 323):
            self.set(0x16, 1)
            self.set(0x3D, 4)
        elif source in (243, 239):
            # An early ground tech requires bit 1 (local flag operand).
            self.dispatch([[1, False, [0, 0x3F800000], [0, 0], [0x20, 0x3F800000]]])
        elif source in (246, 260):
            self.set(0x5E, 1)
        elif source == 369:
            self.y = 300.
            self.support = 0
            self.set(5, 0)
            self.set(0x7D, 1)
        elif source not in (251, 257, 265, 270):
            raise UnsupportedTransition(f"unsupported recovery setup for move {source}")

    def sample(self, keys):
        if keys & ~1023 or keys & 3 == 3 or keys & 12 == 12:
            raise UnsupportedTransition(f"unsupported practice mask 0x{keys:x}")
        current = bytearray(self.neutral)
        current[0] = {0: 8, 1: 4, 2: 0, 4: 2, 5: 3, 6: 1, 8: 6, 9: 5, 10: 7}[keys & 15]
        for i, mask in enumerate((16, 32, 64, 128, 256, 512)):
            old, new = bool(self.last_keys & mask), bool(keys & mask)
            current[3 + i] = (3 if old else 0) if new else (1 if old else 4)
        self.last_keys = keys
        self.samples[:-28] = self.samples[28:]
        # The native input builder synthesizes the punch/kick and chord edges.
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
        native = self.native
        native.cpu.mem_write(self.args, bytes(current))
        native.put(native.stack, "I", native.stop)
        native.cpu.reg_write(UC_X86_REG_ECX, self.args)
        native.cpu.reg_write(UC_X86_REG_ESP, native.stack)
        native.run(0x46C440, native.stop)
        self.samples[-28:] = native.cpu.mem_read(self.args, 28)
        self.native.cpu.mem_write(self.inputs, bytes(self.samples))

    def scan(self, start, end):
        from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_EDI, UC_X86_REG_ESP
        cpu, stack = self.native.cpu, self.native.stack
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_ESP, stack - 0x800)
        cpu.reg_write(UC_X86_REG_EDI, self.actor)
        self.native.run(start, end)

    def select(self):
        native = self.native
        # Never split at 00499fa1 or 0049a139. Unicorn can cache a jump across
        # a former stop address when a later call includes the next block.
        self.scan(0x49876D, 0x498AB1)
        self.scan(0x499EF5, 0x49A1EC)
        definition, = struct.unpack("<I", native.cpu.mem_read(self.actor + 0x2EC, 4))
        next_move = self.tables.indices[definition]
        if next_move != self.current:
            self.tables.prepare(next_move)
            self.current = next_move
            self.move = self.tables.moves[next_move]
        return struct.unpack("<i", native.cpu.mem_read(self.actor + 0x3A4, 4))[0]

    def dispatch(self, script):
        if not script:
            return
        super().dispatch(script)
        facing = self.slot(0x38)
        if facing != self.sign:
            if facing != -self.sign:
                raise UnsupportedTransition("invalid facing")
            # FUN_0049a7f0 preserves world velocity on a scripted turn.
            self.set(0x9E, -self.slot(0x9E))
            self.sign = -self.sign
            self.right = not self.right

    def apply_frame(self, frame, *, variant=False):
        if frame["flags"] & ~1 or frame["destroy"]:
            raise UnsupportedTransition(f"nonstandard frame in move {self.current}")
        self.pushes &= bool(frame["serialized_flags"] & 2)
        self.threat |= bool(frame["serialized_flags"] & 0x100000)
        if frame["serialized_flags"] & 0x40000 or frame["hit"] or frame["clear_hit"]:
            self.descriptor(frame, variant)
        if frame["flags"] & 1:
            if self.incoming is None:
                raise UnsupportedTransition(f"missing incoming descriptor in move {self.current}")
            self.dispatch(self.incoming)
            self.incoming = None
        for spawn in frame["spawns"]:
            if self.current in range(171, 192) and spawn["child"] in (2, 4, 6, 8, 12):
                continue
            if (self.current, spawn["child"]) in ((191, 3), (146, 0)):
                if self.spike or self.ball:
                    raise UnsupportedTransition("overlapping projectiles")
                if spawn["child"] == 3:
                    self.ball = _Projectile(self, spawn)
                else:
                    self.spike = _Projectile(self, spawn)
                continue
            # c.Strong's child 9 and TrapJaw's child 1 are visual effects.
            if (self.current, spawn["child"]) not in ((107, 9), (161, 1), (162, 1), (163, 1)):
                raise UnsupportedTransition(f"child {spawn['child']} in move {self.current}")
        if frame["clear_hit"]:
            self.hit = None
        if frame["hit"] and (variant or not self.repeat):
            self.hit = frame["hit"]
            self.stamp += 1
        self.dispatch(frame["script"])

    def descriptor(self, frame, variant):
        from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_EDI, UC_X86_REG_EDX,
                                      UC_X86_REG_ESP, UC_X86_REG_ESI,
                                      UC_X86_REG_XMM2, UC_X86_REG_XMM3)
        native = self.native
        cpu, stack = native.cpu, native.stack
        # Native offsets from FUN_0044e300. The contact path fills the
        # descriptor's scalar fields immediately before the overlap test.
        native.put(self.args + 0x10, "I", self.args + 0x40 if frame["hit"] else 0)
        native.put(self.args + 0x40, "I", self.actor + 0xC00)
        native.put(self.args + 0x1B, "B", 4 if frame["clear_hit"] else 0)
        native.put(self.args + 0x1C, "I", (frame["serialized_flags"] >> 14) & 16)
        native.put(stack - 0x2DC, "I", self.args)
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_ESP, stack - 0x500)
        cpu.reg_write(UC_X86_REG_ESI, self.actor)
        cpu.reg_write(UC_X86_REG_EDX, self.args)
        cpu.reg_write(UC_X86_REG_EDI, int(variant))
        cpu.reg_write(UC_X86_REG_XMM2, 0x3F600000)
        cpu.reg_write(UC_X86_REG_XMM3, 0x3E4CCCCD)
        native.run(0x49ACD8, 0x49AD9D)

    def begin(self):
        # A connected attack remains installed. The following tick clears
        # contact eligibility even if animation is frozen in hitstop.
        from unicorn.x86_const import UC_X86_REG_ESI
        self.native.cpu.reg_write(UC_X86_REG_ESI, self.actor)
        self.native.run(0x498B07, 0x498B19)

    def eligible(self):
        cpu = self.native.cpu
        flags = cpu.mem_read(self.actor + 0x364, 1)[0]
        installed, = struct.unpack("<I", cpu.mem_read(self.actor + 0x378, 4))
        if bool(installed) != bool(self.hit):
            raise RuntimeError(f"Descriptor latch disagrees with FOIT at move {self.current}")
        return bool(flags & 8 and installed and self.tables.boxes[self.pose - 1][0])

    def apply_record(self, record):
        from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_ECX
        native = self.native
        native.cpu.reg_write(UC_X86_REG_ESI, self.actor)
        native.run(0x49A943, 0x49A978)
        frame = self.move["frames"][record]
        self.pushes = True
        for slot in (0x3D, 0x3F, 0x3A, 0x3E, 0x73, 0x74, 0x78, 0x6B,
                     0x6E, 0x93, 0x96, 0x97, 0x88, 0x8C):
            self.set(slot, 0)
        self.dispatch(self.move["script"])
        if frame["sprites"][1] > 1:
            self.pose = frame["sprites"][1]
        self.apply_frame(frame)
        for variant in frame["variants"]:
            if self.matches(variant["condition"], buffered=True):
                if variant["duration"] is not None:
                    address = self.actor + 0x3A8
                    left, old = struct.unpack("<ii", self.native.cpu.mem_read(address, 8))
                    duration = variant["duration"]
                    self.native.put(address, "ii", left + duration - old, duration)
                self.apply_frame(variant, variant=True)
        tick = self.move["tick"]
        if tick:
            if self.matches(tick["condition"], buffered=True):
                self.apply_frame(tick["frame"], variant=True)
            for variant in tick["frame"]["variants"]:
                if self.matches(variant["condition"], buffered=True):
                    self.apply_frame(variant, variant=True)
        if self.slot(0x3E) == 0:
            self.set(0x3E, 2 if self.support and self.slot(0xCB) <= 0 else 1)
        native.put(native.stack, "I", native.stop)
        native.cpu.reg_write(UC_X86_REG_ESP, native.stack)
        native.cpu.reg_write(UC_X86_REG_ECX, self.actor)
        native.run(0x4984B0, native.stop)
        if self.holding:
            self.holding.settle()

    def animate(self):
        self.set(5, self.support)
        self.threat = False
        if int(self.enemy_x) != int(self.x):
            self.set(0x17, 1 if int(self.enemy_x) > int(self.x) else -1)
        self.native.put(self.actor + 0x2F4, "ff", self.x, self.y + self.native.floor)
        self.native.put(self.actor + 0x328, "ff", *self.pending)
        self.pending = (0, 0)
        self.set(0x14, abs(self.enemy_x - self.x))
        for _ in range(64):
            self.set(0xA0, self.x)
            self.set(0xA1, self.y + self.native.floor)
            last = self.current
            previous, left = struct.unpack("<ii", self.native.cpu.mem_read(self.actor + 0x3A4, 8))
            record = self.select()
            self.repeat = last == self.current and previous == record and left > 1
            self.apply_record(record)
            if self.paired:
                self.set(6, 0)
                self.set(7, 0)
            if self.slot(0x3A) == 0:
                break
        else:
            raise RuntimeError(f"Nonterminating marker loop in move {self.current}")
        return record

    def advance(self, keys):
        flash = self.native.cpu.mem_read(self.actor + 0x33F, 1)[0]
        if keys is not None:
            self.begin()
            self.sample(keys)
        self.animate()
        # Decrement air dash delay and other fighter timers once per real tick.
        from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_XMM4
        self.native.cpu.reg_write(UC_X86_REG_ESI, self.actor)
        self.native.cpu.reg_write(UC_X86_REG_XMM4, 0)
        self.native.run(0x49B931, 0x49BA07)
        if self.holding:
            self.holding.attach(defer=keys is None)
            return self.snapshot()
        delta = (self.slot(0xCA), self.slot(0xCB))
        self.x, self.y, vx, vy, self.support = self.native.step(
            self.x, self.y, self.slot(0x9E), self.slot(0x9F), self.slot(0x8E), self.support,
            self.slot(0x36), self.slot(0x37), self.slot(0x3B), self.sign, delta,
            bounds=self.fighter["camera_bounds"] if self.paired and self.slot(0xA3) == 1 else None)
        self.set(0x9E, vx)
        self.set(0x9F, vy)
        self.tick_children()
        if self.spike or self.ball:
            # The stage applies flash masks after updating actors. A child
            # already present at onset pauses unless it inherits the caster
            # exemption. Children created later never received the mask.
            child = self.spike or self.ball
            next_flash = self.native.cpu.mem_read(self.actor + 0x33F, 1)[0]
            if flash != next_flash and not (int(child.slot(0x8F)) & 0x1080):
                child.suppressed = bool(next_flash)
        if not self.paired and (not 200 < self.x < 3550 or self.sign * (self.enemy_x - self.x) < 375):
            raise UnsupportedTransition("outside the isolated whiff fixture")
        return self.snapshot()

    def tick_children(self):
        if self.spike and not self.spike.tick():
            self.spike = None
        if self.ball and not self.ball.tick():
            self.ball = None

    def snapshot(self):
        record, left = struct.unpack("<ii", self.native.cpu.mem_read(self.actor + 0x3A4, 8))
        return dict(move=self.current, record=record, ticks_left=left - 1, pose=self.pose,
                    x=self.x, y=self.y, vx=self.sign * self.slot(0x9E), vy=self.slot(0x9F), facing=int(self.right),
                    active=int(self.hit is not None), eligible=int(self.eligible()),
                    damage=self.hit["damage"] if self.hit else 0,
                    spikes=int(self.spike is not None), spike_x=self.spike.x if self.spike else 0,
                    ball_x=self.ball.x if self.ball else 0, ball_y=self.ball.y if self.ball else 0)


class FiliaReference:
    def __init__(self, exe, dump, data, module_dir=None):
        if module_dir is not None:
            sys.path.insert(0, str(module_dir))
        import pefile
        from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
        from unicorn.x86_const import UC_X86_REG_MXCSR
        image = Path(exe).read_bytes()
        if hashlib.sha256(image).hexdigest() != EXE_SHA256:
            raise ValueError("The original executable does not match the pinned x86 build")
        if hashlib.sha256((Path(data) / "characters-foits.gfs").read_bytes()).hexdigest() != FOIT_SHA256:
            raise ValueError("Unexpected characters-foits.gfs for this x86 build")
        self.fighter = json.loads(subprocess.check_output([dump, data, "filia"], timeout=120))
        self.points_args = [dump, data, "filia", "--points"]
        boxes = json.loads(subprocess.check_output([dump, data, "filia", "--boxes"], timeout=120))
        pe = pefile.PE(data=image, fast_load=True)
        cpu = Uc(UC_ARCH_X86, UC_MODE_32)
        base = pe.OPTIONAL_HEADER.ImageBase
        cpu.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
        cpu.mem_write(base, pe.get_memory_mapped_image())
        arena = 0x2000000
        cpu.mem_map(arena, 0xB0000)
        cpu.mem_map(0, 0x1000)
        cpu.reg_write(UC_X86_REG_MXCSR, 0x1F80)
        self.native = _Engine(cpu, arena, arena + 0x1F000)
        self.native.put(0x2C, "I", arena + 0x8C000)
        self.native.put(arena + 0x8C000, "I", arena + 0x8D000)
        self.native.put(arena + 0x8D004, "I", 0x7FFFFFFF)
        self.native.put(arena + 0x6014, "i", 2000)
        self.tables = _Tables(self.native, self.fighter["moves"], boxes)

    def run(self, inputs, right=True, x=None, floor=64., gap=780., p2_inputs=None, recovery_source=None):
        if int(floor) != floor:
            raise ValueError("Flat-stage floor must be integral")
        if x is None:
            left = 1200. if gap == 1300 else 1500.
            x = left if right else 3750. - left
        self.native.set_floor(int(floor))
        if p2_inputs is not None:
            if not hasattr(self, "collision"):
                self.collision = _Collision(self)
            yield from self.collision.replay(self, inputs, p2_inputs, right, x, gap, recovery_source)
            return
        trial = _Trial(self.native, self.tables, self.fighter, right, x, gap)
        for tick, keys in enumerate(inputs):
            try:
                yield dict(tick=tick, **trial.advance(keys))
            except UnsupportedTransition as error:
                raise UnsupportedTransition(f"tick {tick}, {error}") from error


class _Throw:
    """One attached victim. The owner drives the original target record clock."""

    def __init__(self, scene, first, second, hits, side=0):
        self.scene, self.native = scene, scene.native
        self.side = side
        self.owner, self.target, self.hits = first, second, hits
        if first.spike or first.ball or second.spike or second.ball:
            raise UnsupportedTransition("projectile active at throw capture")
        selected, = struct.unpack("<I", scene.cpu.mem_read(second.actor + 0x2EC, 4))
        stun = second.tables.throw_stun
        if selected != second.tables.prepare(stun):
            raise RuntimeError("Unexpected native throw stun definition")
        second.current, second.move = stun, second.tables.moves[stun]
        first.holding = self
        first.set(9, 1)
        first.advance(None)

    def call(self, address, actor, *args):
        from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_ECX, UC_X86_REG_EAX
        native = self.native
        native.put(native.stack, "I" * (1 + len(args)), native.stop, *args)
        native.cpu.reg_write(UC_X86_REG_ESP, native.stack)
        native.cpu.reg_write(UC_X86_REG_ECX, actor)
        native.run(address, native.stop)
        return native.cpu.reg_read(UC_X86_REG_EAX)

    def settle(self):
        # 004978c0 counts hits and applies damage separately, even when the
        # record immediately advances. Omit HUD and replay callbacks.
        first, second = self.owner, self.target
        count, damage = int(first.slot(0x73)), int(first.slot(0x74))
        if count:
            combo, = struct.unpack("<i", self.native.cpu.mem_read(second.actor + 0x36C, 4))
            self.native.put(second.actor + 0x36C, "i", count + combo)
            self.hits[self.side] += count
        if damage:
            amount = self.call(0x49DD80, second.actor, damage, first.actor)
            second.set(0x40, second.slot(0x40) - amount)
        first.set(0x73, 0)
        first.set(0x74, 0)

    def attach(self, *, defer):
        from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_EBP, UC_X86_REG_XMM4
        first, second = self.owner, self.target
        native, scene = self.native, self.scene
        selector = int(first.slot(0x6F))
        if not selector or abs(selector) > len(second.move["frames"]):
            raise UnsupportedTransition(f"invalid throw record {selector}")
        native.put(first.actor + 0x2FC, "ii", int(first.x), int(first.y + native.floor))
        native.put(first.actor + 0x346, "H", first.support)
        native.cpu.reg_write(UC_X86_REG_ESI, first.actor)
        native.cpu.reg_write(UC_X86_REG_EBP, native.stack)
        native.cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x400)
        native.cpu.reg_write(UC_X86_REG_XMM4, 0)
        native.run(0x49BA6C, 0x49BB7D)
        native.put(scene.native_frame(first) + 4, "I", scene.sprite(first.tables, first.pose))
        pose = second.move["frames"][abs(selector) - 1]["sprites"][1]
        native.put(scene.native_frame(second, abs(selector) - 1) + 4, "I", scene.sprite(second.tables, pose))
        first.set(0x6F, abs(selector))
        self.call(0x4978C0, first.actor, 1)
        if selector < 0:
            self.call(0x497850, second.actor, first.actor)
            first.holding = None
            first.set(9, 0)
            first.body = second.body = None
        # The post-contact rescan at 004a0f82 follows the point movement
        # pass. The next commit propagates any offset to the linked victim.
        if defer:
            first.pending = (first.slot(0xCA), first.slot(0xCB))
        else:
            self.call(0x49C7B0, first.actor)
            first.x, y = struct.unpack("<ff", native.cpu.mem_read(first.actor + 0x2F4, 8))
            first.y = y - native.floor
            first.support, = struct.unpack("<H", native.cpu.mem_read(first.actor + 0x346, 2))
        second.x, y = struct.unpack("<ff", native.cpu.mem_read(second.actor + 0x2F4, 8))
        second.y = y - native.floor
        second.support, = struct.unpack("<H", native.cpu.mem_read(second.actor + 0x346, 2))
        second.sign = int(second.slot(0x38))
        second.right = second.sign > 0
        self.record, = struct.unpack("<i", native.cpu.mem_read(second.actor + 0x3A4, 4))
        if self.record != abs(selector) - 1 or second.sign not in (-1, 1):
            raise RuntimeError("Inconsistent throw attachment")
        second.pose = pose

    def tick(self, keys):
        target = self.target
        target.begin()
        target.sample(keys)
        if self.owner.holding:
            target.repeat = False
            target.set(5, target.support)
            target.set(0xA0, target.x)
            target.set(0xA1, target.y + self.native.floor)
            target.apply_record(self.record)


class _Collision:
    """Flat-stage body push, native contacts and their reaction records."""

    second_player_flash = False

    def __init__(self, reference):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_EIP
        self.boxes = reference.tables.boxes
        self.points_args = reference.points_args
        self.points = None
        self.sprites = {}
        self.native = reference.native
        self.scratch = self.native.entity + 0x80000
        self.cpu = self.native.cpu

        # The body-push routine looks up a category string only relevant to
        # captured fighters. Captures bypass this pass entirely.
        def uncaptured(cpu, address, size, data):
            cpu.reg_write(UC_X86_REG_EAX, 0)
            cpu.reg_write(UC_X86_REG_EIP, address + size)

        # FS exception data and an empty game mode for the original contact
        # routine. Unused presentation callbacks stay idle.
        self.native.put(0xC5D33C, "I", self.scratch + 0xA000)
        for address, name in ((0xC6DEC4, "Victim"), (0xC6DECC, "Hips"),
                              (0xC5EFF8, "RespectMinScalingAtMaxUndizzy"), (0xC5F030, "Lv3"),
                              (0xC5F078, "Lv3IfFlag25"), (0xC5EFF0, "Lv5"),
                              (0xC5F004, "Lv5IfFlag25"), (0xC5F054, "NoComboHit")):
            value = 0x1505
            for ch in name.upper().encode("ascii"):
                value = (value * 33 ^ ch) & 0xFFFFFFFF
            self.native.put(address, "I", value)
        self.cpu.hook_add(UC_HOOK_CODE, uncaptured, begin=0x49D84C, end=0x49D84C)
        # The attachment links are complete before the immediate rescan.
        def capture(cpu, address, size, data):
            cpu.emu_stop()
        self.cpu.hook_add(UC_HOOK_CODE, capture, begin=0x4A0F82, end=0x4A0F82)

    def world(self, point, group):
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
        native, cpu = self.native, self.cpu
        entity = self.scratch + 0x2100
        output = self.scratch + 0x3100
        native.put(entity + 0x2FC, "ii", int(point.x), int(point.y + native.floor))
        native.put(entity + 0x290, "ff", point.slot(0xA4), point.slot(0xA5))
        native.put(entity + 0xE0, "f", point.sign)
        result = []
        for box in self.geometry(point)[group]:
            native.put(native.stack, "II4i", native.stop, output, *box)
            cpu.reg_write(UC_X86_REG_ECX, entity)
            cpu.reg_write(UC_X86_REG_ESP, native.stack)
            native.run(0x49E350, native.stop)
            result.append(struct.unpack("<4i", cpu.mem_read(output, 16)))
        return result

    def body(self, point):
        boxes = self.world(point, 2)
        if not boxes or not point.pushes:
            return None
        x, y = int(point.x), int(point.y + self.native.floor)
        top, bottom, left, right = boxes[0]
        return (x, y, top - y, bottom - y, left - x, right - x)

    def separate(self, first, second):
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_ESP
        native, cpu = self.native, self.cpu
        base = self.scratch
        prior = (first.body, second.body)
        current = (self.body(first), self.body(second))
        if all(current):
            native.put(0xC5EE6C, "ii", 0, 0)
            for i, point in enumerate((first, second)):
                address = base + i * 0x1000
                cpu.mem_write(address, bytes(0x400))
                native.put(address + 0x6C, "f", 1)
                native.put(address + 0xD0, "f", point.slot(0x34))
                native.put(address + 0xE0, "f", 1)
                native.put(address + 0x290, "2f", 1, 1)
                native.put(address + 0x2FC, "2i", *current[i][:2])
                native.put(address + 0x30C, "7i", *(prior[i] or current[i]), int(bool(prior[i])))
                native.put(address + 0x364, "B", 1)
                top, bottom, left, right = current[i][2:]
                native.put(address + 0x3C4, "4i", -top, -bottom, left, right)
            native.put(native.stack, "I", native.stop)
            cpu.reg_write(UC_X86_REG_ECX, base)
            cpu.reg_write(UC_X86_REG_EDX, base + 0x1000)
            cpu.reg_write(UC_X86_REG_ESP, native.stack)
            native.run(0x49D2B0, native.stop)
            if cpu.reg_read(UC_X86_REG_EAX) & 255:
                for i, point in enumerate((first, second)):
                    address = base + i * 0x1000
                    # Reapply the camera limit after push as in 0058d86d.
                    # The box above is already mirrored, the actor here
                    # needs actual facing and the unmodified definition.
                    native.put(address + 0xE0, "f", point.sign)
                    native.put(address + 0x238, "f", point.slot(0x8E))
                    native.put(address + 0x288, "ff", point.slot(0xA2), point.slot(0xA3))
                    native.put(address + 0x2D4, "I", address)
                    native.put(address + 0x2F4, "ff", point.x, point.y + native.floor)
                    native.put(address + 0x330, "I", address + 0x400)
                    native.put(address + 0x760, "4i", *point.fighter["camera_bounds"])
                    native.put(address + 0x346, "H", getattr(point, "support", point.y <= 0))
                    native.put(native.stack, "I", native.stop)
                    cpu.reg_write(UC_X86_REG_ECX, address)
                    cpu.reg_write(UC_X86_REG_ESP, native.stack)
                    native.run(0x49C7B0, native.stop)
                    point.x, world_y = struct.unpack("<ff", cpu.mem_read(address + 0x2F4, 8))
                    point.y = world_y - native.floor
                    point.support, = struct.unpack("<H", cpu.mem_read(address + 0x346, 2))
        first.body, second.body = self.body(first), self.body(second)

    def geometry(self, point):
        return self.boxes[point.pose - 1]

    def contact_supported(self, attacker):
        return (97 <= attacker.current <= 120 or 148 <= attacker.current <= 168
                or attacker.current in (130, 131, 172, 173, 177, 178, 182, 183, 184, 185, 188, 196, 406, 407))

    def native_contact(self, attacker, defender):
        """Run FUN_0049e470 against the current untransformed FOIT sprites."""
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP
        native, cpu = self.native, self.cpu
        hit = attacker.hit
        projectile = isinstance(attacker, _Projectile)
        if (not projectile and hit["hit_flags"] & 4) or hit["child_on_hit"] != -2:
            raise UnsupportedTransition(f"conditional or capture descriptor in move {attacker.current}")
        if not (projectile or self.contact_supported(attacker)):
            raise UnsupportedTransition(f"non-normal contact in move {attacker.current}")
        descriptor, output, stack = attacker.actor + 0xC00, self.scratch + 0x4100, native.stack
        native.put(descriptor, "IfHhHHH8B", hit["effect"], hit["minimum_scaling"], hit["stun"],
                   -2, hit["damage"], hit["chip"], hit["stop"], hit["reaction"], hit["height"],
                   *hit["responses"], hit["strength"], (hit["hit_flags"] >> 5) | ((hit["extra_flags"] & 31) << 3))
        native.put(descriptor + 0x2C, "f", hit["meter"])
        # 0049f165 selects an incoming script using the victim's stance,
        # floor flag and vertical velocity. A launch during hitstop can
        # leave support set even though the airborne script must run.
        # Carry distinct pointers through 004a0370/004a0c6d. apply_frame()
        # dispatches the selected FOIT expression list on the later marker.
        incoming = (descriptor + 0x340, descriptor + 0x380)
        cpu.mem_write(incoming[0], bytes(0x80))
        native.put(descriptor + 0x1C, "II", *incoming)
        native.put(descriptor + 0x24, "I", 0)
        if hit["hit_flags"] & 4:
            predicates = hit["scripts"][2]
            if not predicates or 0x80 + 36 * len(predicates) > 0x340:
                raise UnsupportedTransition("invalid projectile predicate length")
            for i, (op, comparison, left, other, right) in enumerate(predicates):
                if not comparison:
                    raise UnsupportedTransition("projectile predicate is not a comparison")
                node = descriptor + 0x80 + i * 36
                following = node + 36 if i + 1 < len(predicates) else 0
                native.put(node, "9I", *left, *other, *right, 1, following, op)
            native.put(descriptor + 0x24, "I", descriptor + 0x80)
        for i, point in enumerate((attacker, defender)):
            actor = point.actor
            x, y = int(point.x), int(point.y + native.floor)
            native.put(actor + 0x2FC, "ii", x, y)
            native.put(actor + 0x2F4, "ff", point.x, point.y + native.floor)
            native.put(actor + 0x280, "ff", point.x, point.y + native.floor)
            native.put(actor + 0x346, "H", point.support if not projectile or i else 0)
            geometry = self.geometry(point)
            pushes = geometry[2]
            native.put(actor + 0x3C4, "4i", *(pushes[0] if pushes else (0, 0, 0, 0)))
            sprite = self.scratch + 0x5000 + 0x2000 * i
            rects = sprite + 0x100
            group = geometry[i]
            end = rects + len(group) * 16
            if end > sprite + 0x2000:
                raise ValueError("Too many rectangles")
            for j, rect in enumerate(group):
                native.put(rects + j * 16, "4i", *rect)
            native.put(sprite + 0x68 + 12*i, "3I", rects, end, end)
            frame = self.native_frame(point)
            native.put(frame + 4, "I", sprite)
        if projectile:
            native.put(attacker.actor + 0x378, "I", descriptor)
            native.put(attacker.actor + 0x364, "B", 8)
        native.put(defender.actor + 0x366, "B", 64)
        native.put(defender.actor + 0x378, "I", 0)
        native.put(defender.actor + 0x364, "B", 0)
        native.put(0, "I", 0)
        cpu.mem_write(output, bytes(20))
        mode = 2 if hit["height"] & 4 else 1
        native.put(stack, "7I", native.stop, defender.actor, output, output + 8, output + 12, output + 16, mode)
        cpu.reg_write(UC_X86_REG_ECX, attacker.actor)
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.emu_start(0x49E470, 0x4A1269, count=250000)
        end = cpu.reg_read(UC_X86_REG_EIP)
        if end == 0x4A0F82:
            a, = struct.unpack("<I", cpu.mem_read(attacker.actor + 0x338, 4))
            b, = struct.unpack("<I", cpu.mem_read(defender.actor + 0x334, 4))
            if (a, b) != (defender.actor, attacker.actor):
                raise RuntimeError("Incomplete capture links")
            native.put(0, "I", 0)
            self.source_direction(defender)
            return "capture"
        if end != 0x4A1269:
            raise RuntimeError("Native contact did not reach a return path")
        if (cpu.reg_read(UC_X86_REG_EAX) & 255) == 0 or cpu.mem_read(output + 16, 1)[0]:
            return None
        flags = cpu.mem_read(defender.actor + 0x366, 1)[0]
        if not flags & 1:
            raise UnsupportedTransition("non-strike contact")
        blocked = bool(flags & 2)
        defender.set(6 + blocked, 1)
        native.put(defender.actor + 0x366, "B", flags & ~3)
        selected, = struct.unpack("<I", cpu.mem_read(defender.actor + 0x380, 4))
        if selected not in incoming:
            raise UnsupportedTransition(f"unknown incoming script in move {attacker.current}")
        defender.incoming = hit["scripts"][incoming.index(selected)]
        self.source_direction(defender)
        defender.animate()
        if defender.incoming is not None:
            raise UnsupportedTransition("reaction without descriptor dispatch")
        return blocked

    def source_direction(self, defender):
        # FUN_004981d0 reads the actual last attacker (+2e0) for slot 18.
        # This may differ from the opponent side when a projectile crosses.
        from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_XMM2, UC_X86_REG_XMM4
        self.cpu.reg_write(UC_X86_REG_EDI, defender.actor)
        self.cpu.reg_write(UC_X86_REG_XMM2, 0x3F800000)
        self.cpu.reg_write(UC_X86_REG_XMM4, 0xBF800000)
        self.native.run(0x4983DA, 0x498423)

    def sprite(self, tables, pose):
        if self.points is None:
            self.points = json.loads(subprocess.check_output(self.points_args, timeout=120))
            if len(self.points) != len(self.boxes):
                raise ValueError("Mismatched sprite and geometry counts")
        if pose not in self.sprites:
            x, y, dx, dy, points = self.points[pose - 1]
            sprite = self.sprites[pose] = tables.allocate(0x100 + len(points) * 12)
            self.native.put(sprite, "2i8x2i", x, y, dx, dy)
            start, end = sprite + 0x100, sprite + 0x100 + len(points) * 12
            self.native.put(sprite + 0x5C, "3I", start, end, end)
            for i, point in enumerate(points):
                self.native.put(start + i * 12, "Iii", *point)
        return self.sprites[pose]

    def native_frame(self, point, record=None):
        def pointer(address):
            return struct.unpack("<I", self.cpu.mem_read(address, 4))[0]
        if record is None:
            record = pointer(point.actor + 0x3A4)
        definition = pointer(point.actor + 0x2EC)
        return pointer(pointer(pointer(definition + 0x10)) + 4 * record)

    def freeze(self, point, keys):
        from unicorn.x86_const import (UC_X86_REG_ECX, UC_X86_REG_ESI, UC_X86_REG_XMM1,
                                      UC_X86_REG_XMM2)
        point.begin()
        point.sample(keys)
        point.scan(0x49876D, 0x498AB1)
        self.cpu.reg_write(UC_X86_REG_ESI, point.actor)
        self.cpu.reg_write(UC_X86_REG_ECX, 1)
        self.cpu.reg_write(UC_X86_REG_XMM1, 0)
        self.cpu.reg_write(UC_X86_REG_XMM2, 0x3F800000)
        point.scan(0x499A61, 0x499AB2)
        # Child actors have their own clock, independent of point hitstop.
        point.tick_children()

    def tick_stun(self, point):
        from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_XMM1
        self.cpu.reg_write(UC_X86_REG_ESI, point.actor)
        self.cpu.reg_write(UC_X86_REG_XMM1, 0)
        point.scan(0x498ED1, 0x498F2C)

    def push_force(self, defender, opponent):
        from unicorn.x86_const import (UC_X86_REG_ECX, UC_X86_REG_ESI, UC_X86_REG_XMM1,
                                      UC_X86_REG_XMM2)
        if defender.slot(0x5F) <= 0:
            return
        self.native.put(opponent.actor + 0x328, "ff", 0, 0)
        self.native.put(defender.actor + 0x37C, "I", opponent.actor)
        self.cpu.reg_write(UC_X86_REG_ESI, defender.actor)
        self.cpu.reg_write(UC_X86_REG_ECX, 1)
        self.cpu.reg_write(UC_X86_REG_XMM1, 0)
        self.cpu.reg_write(UC_X86_REG_XMM2, 0x3F800000)
        defender.scan(0x49BF24, 0x49BFC9)
        dx, = struct.unpack("<f", self.cpu.mem_read(opponent.actor + 0x328, 4))
        if dx:
            opponent.x, opponent.y, _, _, opponent.support = opponent.native.step(
                opponent.x, opponent.y, 0, 0, opponent.slot(0x8E), opponent.support,
                0, 0, 4, opponent.sign, (dx, 0), bounds=opponent.fighter["camera_bounds"])

    def participants(self, reference, right, x, gap):
        native2 = copy(self.native)
        native2.entity += 0x40000
        first = _Trial(self.native, reference.tables, reference.fighter, right, x, gap, True)
        second = _Trial(native2, reference.tables, reference.fighter, not right, first.enemy_x, gap, True)
        return first, second

    def capture(self, source, target, hits, side):
        if source.current not in (117, 118, 119, 120, 130, 131) or side:
            raise UnsupportedTransition(f"capture in move {source.current}")
        _Throw(self, source, target, hits)

    def extra_fields(self, first, second):
        return {}

    def replay(self, reference, p1_inputs, p2_inputs, right, x, gap, recovery_source=None):
        first, second = self.participants(reference, right, x, gap)
        if recovery_source is not None:
            first.seed_recovery(recovery_source)
        second.set(0x19, 2)
        viewport = _Viewport(first)
        for player, opponent in ((first, second), (second, first)):
            player.viewport = viewport
            self.native.put(player.actor + 0x2D8, "I", opponent.actor)
            player.set(0x40, 15500)
            player.set(0x41, 15500)
            player.set(0x26, 0)
            player.set(0x1A, 1)
            player.body = self.body(player)
        hits, blocks = [0, 0], [0, 0]
        consumed = [None, None]
        for tick, (p1, p2) in enumerate(zip(p1_inputs, p2_inputs, strict=True)):
            try:
                viewport.pair(first, second, tick == 0)
                first.enemy_x, second.enemy_x = second.x, first.x
                first.set(8, int(second.threat))
                second.set(8, int(first.threat))
                frozen1, frozen2 = first.slot(0x34) > 0, second.slot(0x34) > 0
                holding = first.holding or second.holding
                # 00589530 reads the mask committed after the previous
                # fighter update. It samples input before the mask check.
                suppressed = self.cpu.mem_read(first.actor + 0x33F, 1)[0]
                suppressed1 = self.cpu.mem_read(second.actor + 0x33F, 1)[0]
                if second.holding:
                    second.advance(p2)
                    holding.tick(p1)
                elif suppressed1:
                    first.sample(p1)
                elif frozen1:
                    self.freeze(first, p1)
                else:
                    first.advance(p1)
                if holding and holding.owner is second:
                    pass  # Both clocks advanced with the second player's capture.
                elif holding:
                    holding.tick(p2)
                elif suppressed:
                    second.sample(p2)
                elif frozen2:
                    self.freeze(second, p2)
                else:
                    second.advance(p2)
                if not self.second_player_flash and self.cpu.mem_read(second.actor + 0x33F, 1)[0]:
                    raise UnsupportedTransition("second player super flash")
                if not frozen1 and not suppressed1:
                    self.push_force(first, second)
                if not frozen2 and not suppressed:
                    self.push_force(second, first)
                if not suppressed1:
                    self.tick_stun(first)
                if not suppressed:
                    self.tick_stun(second)
                # 0058d86d checks push after stop clocks have advanced.
                # 0049d2b0 handles the case where both stops remain positive.
                if not holding:
                    self.separate(first, second)
                # Contact checks read the new mask, even on its first tick.
                mask = (self.cpu.mem_read(first.actor + 0x33F, 1)[0] or
                        self.cpu.mem_read(second.actor + 0x33F, 1)[0])
                if not holding and not mask and not (frozen1 and frozen2):
                    if first.hit and second.hit:
                        raise UnsupportedTransition("simultaneous strikes")
                    for i, (source, target, frozen) in enumerate(((first, second, frozen1), (second, first, frozen2))):
                        child = source.spike or source.ball
                        if child and child.hit and not child.connected and not child.suppressed:
                            blocked = self.native_contact(child, target)
                            if blocked is not None:
                                blocks[i] += int(blocked)
                                hits[i] += int(not blocked)
                                child.connected = True
                        if not source.eligible() or source.stamp == consumed[i] or frozen:
                            continue
                        blocked = self.native_contact(source, target)
                        if blocked == "capture":
                            if source.fighter["entity_name"] == "Filia" and source.current == 188 and i == 0:
                                from original_fenrir import finish_fenrir
                                yield from finish_fenrir(self, first, second, tick, p1_inputs, p2_inputs, hits, blocks)
                                return
                            self.capture(source, target, hits, i)
                            break
                        if blocked is not None:
                            blocks[i] += int(blocked)
                            hits[i] += int(not blocked)
                            consumed[i] = source.stamp
                out = dict(first.snapshot(), tick=tick, hits=hits[0], blocked=blocks[0], stop=int(first.slot(0x34)),
                           life=int(first.slot(0x40)), p2_hits=hits[1], p2_blocked=blocks[1],
                           p2_stop=int(second.slot(0x34)), p2_life=int(second.slot(0x40)),
                           p2_x=second.x, p2_y=second.y, p2_pose=second.pose, p2_facing=int(second.right),
                           p2_vx=second.slot(0x9E) * second.sign, p2_vy=second.slot(0x9F))
                out.update(self.extra_fields(first, second))
                yield out
            except UnsupportedTransition as exc:
                raise UnsupportedTransition(f"tick {tick}, {exc}") from exc

