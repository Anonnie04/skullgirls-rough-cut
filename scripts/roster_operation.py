"""Operation's original point grab, helper transfer and airborne recapture."""

import re

from filia_reference import _Throw, UnsupportedTransition
from roster_spawn_captures import _HelperLink
from roster_spawn_scene import _read


CHARACTERS = frozenset({"valentine"})


def affects(case, frames=None, reason=None):
    return case.get("character") in CHARACTERS and bool(
        re.fullmatch(r"tick \d+, capture in Operation_GrabAttempt", reason or ""))


def _holding(actor):
    """Publish slot 9 from both directions of the native attachment."""
    from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_XMM2
    n = actor.native
    n.cpu.reg_write(UC_X86_REG_EDI, actor.actor)
    n.cpu.reg_write(UC_X86_REG_XMM2, 0x3F800000)
    n.run(0x49824A, 0x498269)
    return actor.slot(9)


class _Carrier(_HelperLink):
    """A transferred grab already has a target and an active record scan."""

    def __init__(self, manager, request):
        point, victim = manager.owner, manager.target
        if getattr(manager, "operation", None) or not point.holding or _read(point, 0x338) != victim.actor:
            raise UnsupportedTransition("missing Operation point link")
        self.scene = manager.scene
        self.hits, self.side = point.holding.hits, manager.side
        self.target = victim
        self.owner = child = manager.spawn(point, request)
        self.native = child.native
        if not child.fresh or _read(child, 0x2E0) != victim.actor or _read(child, 0x2D4) != point.actor:
            manager.stop("unexpected Operation carrier initializer")
        self.viewport = point.viewport
        self.update, self.advance, self.ordinary = self.viewport.update, victim.advance, child.tick
        self.queued = None
        self.born = True

        # 0049A62B runs the new actor immediately, before the emitting
        # point commits its movement. Claim the victim after the first
        # record but before 004985C0 rescans slot 9 on the next marker.
        record = child.apply_record

        def checked(index):
            record(index)
            if int(child.slot(0x8F)) & 0x200:
                if child.current or index or child.holding:
                    manager.stop("unexpected Operation transfer marker")
                self.claim()

        child.apply_record = checked
        try:
            self.animate()
        finally:
            child.apply_record = record
        if child.holding is not self:
            manager.stop("missing Operation carrier claim")
        manager.operation = self
        child.connected, child.born = True, False
        child.tick = self.carry
        victim.advance = self.defer
        self.viewport.update = self.camera

    def claim(self):
        from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_ESI, UC_X86_REG_ESP
        h, v, n = self.owner, self.target, self.native
        point = h.parent
        if _read(v, 0x334) != point.actor or _read(h, 0x338):
            h.manager.stop("unexpected prior Operation holder")
        n.put(n.stack - 0x2F4, "I", n.stack - 0x50)
        n.put(n.stack - 0x50, "I", self.scene.native_frame(h))
        n.cpu.reg_write(UC_X86_REG_EBP, n.stack)
        n.cpu.reg_write(UC_X86_REG_ESI, h.actor)
        n.cpu.reg_write(UC_X86_REG_ESP, n.stack - 0x500)
        n.run(0x49B7CB, 0x49B8EF)
        if (_read(point, 0x338) or _read(v, 0x334) != h.actor or _read(h, 0x338) != v.actor or
                int(h.slot(0x8F)) & 0x200 or _holding(h) != 1 or _holding(point) != 0):
            h.manager.stop("native Operation transfer failed")
        point.holding = None
        point.body = v.body = None
        h.holding = self

    def animate(self):
        from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_XMM4
        h, n = self.owner, self.native
        h.begin()
        h.enemy_x = h.parent.enemy_x
        h.set(0x96, 0)
        h.animate()
        if h.dead or h.holding is not self or h.slot(0x39) or h.slot(0x6F) <= 0 or h.hit:
            h.manager.stop("unverified Operation carrier branch")
        n.cpu.reg_write(UC_X86_REG_ESI, h.actor)
        n.cpu.reg_write(UC_X86_REG_XMM4, 0)
        n.run(0x49B931, 0x49BA07)
        self.attach(defer=False)
        h.set(0xA0, h.x)
        h.set(0xA1, h.y + n.floor)

    def camera(self, snap):
        h, v, view = self.owner, self.target, self.viewport
        rider, body = view.rider, view.bodies[1 - self.side]
        view.actor(rider, self.side, h.x, h.y, h.right, h.fighter["camera_bounds"])
        view.put(rider + 0x28C, "f", h.slot(0xA3))
        view.put(rider + 0x2DC, "I", body)
        view.put(rider + 0x338, "I", body)
        view.put(body + 0x334, "I", rider)
        view.put(rider + 0x1C8, "f", h.slot(0x72))
        view.put(rider + 0x1D4, "ff", h.slot(0x75), h.slot(0x76))
        view.put(body + 0x290, "ff", v.slot(0xA4), v.slot(0xA5))
        view.put(body + 0x2EC, "I", v.tables.definitions[v.current])
        view.put(body + 0x3A4, "i", self.record)
        return self.update(snap)

    def defer(self, keys):
        if self.queued is not None or keys:
            self.owner.manager.stop("unverified input during Operation carry")
        self.queued = keys
        return self.target.snapshot()

    def carry(self):
        # The emission pass has already updated the new actor once.
        if self.born:
            self.born = False
            return
        h, view = self.owner, self.viewport
        if self.queued is None or self.target.slot(0x34) or h.slot(0x34):
            h.manager.stop("unexpected Operation carrier clock")
        view.actor(view.rider, self.side, h.x, h.y, h.right, h.fighter["camera_bounds"])
        h.set(0x0D, view.edge(view.rider))
        for slot, value in zip((15, 16, 18, 17), view.get(view.base + 0x23C, "4f")):
            h.set(slot, value)
        self.animate()
        self.tick(self.queued)
        self.queued = None

    def contact(self, original):
        # 0049E561 reads the victim's physical holder. With bit 400 on
        # the holder, 0049E5EC takes its hurt boxes. 004A0F05 still
        # receives the original victim. Keep the actual target argument.
        h, n = self.owner, self.native
        if _read(self.target, 0x334) != h.actor or not int(h.slot(0x8F)) & 0x400:
            h.manager.stop("missing Operation holder on recapture")
        sprite = self.scene.sprite(h.parent.tables, h.pose)
        frame = self.scene.native_frame(h)
        if _read_frame(n, frame) != sprite:
            h.manager.stop("unexpected Operation attachment sprite")
        boxes = self.scene.geometry(h)[1]
        # Private tail of this child's actor slot, outside point and
        # category storage. The sprite descriptor itself is shared.
        start = h.actor + 0x12000
        end = start + 16 * len(boxes)
        if not boxes or end > start + 0x1000 or h.registry is not None:
            h.manager.stop("unsupported Operation carrier geometry")
        for i, rect in enumerate(boxes):
            n.put(start + 16 * i, "4i", *rect)
        old = bytes(n.cpu.mem_read(sprite + 0x74, 12))
        n.put(sprite + 0x74, "3I", start, end, end)
        n.put(h.actor + 0x2FC, "ii", int(h.x), int(h.y + n.floor))
        try:
            return original(h.parent, self.target)
        finally:
            n.cpu.mem_write(sprite + 0x74, old)

    def recaptured(self):
        h, v, view = self.owner, self.target, self.viewport
        if _read(h, 0x338) or _holding(h) or self.queued is not None:
            h.manager.stop("Operation carrier did not detach")
        h.holding = h.manager.operation = None
        h.tick, v.advance, view.update = self.ordinary, self.advance, self.update
        view.put(view.rider + 0x338, "I", 0)
        view.put(view.rider + 0x2DC, "I", 0)
        view.put(view.bodies[1 - self.side] + 0x334, "I", 0)


def _read_frame(native, address):
    return int.from_bytes(native.cpu.mem_read(address + 4, 4), "little")


class _Point(_Throw):
    def tick(self, keys):
        if self.owner.holding:
            return super().tick(keys)
        # 0058C0A1 saved the victim before the original point update.
        # It is still visited once on the transfer tick.
        carrier = getattr(self.owner.spawn_objects, "operation", None)
        if not carrier or not carrier.born:
            raise UnsupportedTransition("unverified Operation release")
        carrier.tick(keys)


def _install(scene, owner):
    ordinary, advance = owner.apply_frame, owner.advance

    def frame(record, *, variant=False):
        if owner.current == 239 and record["spawns"]:
            rest = []
            for request in record["spawns"]:
                if request["child"] == 24:
                    _Carrier(owner.spawn_objects, request)
                else:
                    rest.append(request)
            record = dict(record, spawns=rest)
        if owner.current == 245 and not variant and record["sprites"][1] == 1:
            # 0049DD30 uses the selected sprite even on the hidden
            # landing record. Do not retain the preceding airborne pose.
            owner.pose = 1
        return ordinary(record, variant=variant)

    def step(keys):
        if keys is not None and owner.holding and owner.slot(0x34) > 0:
            scene.freeze(owner, keys)
            return owner.snapshot()
        return advance(keys)

    owner.apply_frame, owner.advance = frame, step


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_operation", False):
        return
    contact, capture = scene.native_contact, scene.capture

    def check(source, target):
        manager = getattr(source, "spawn_objects", None)
        carrier = getattr(manager, "operation", None)
        if carrier and source.current == 240 and manager.target is target:
            return carrier.contact(contact)
        return contact(source, target)

    def begin(owner, victim, hits, side):
        if owner.tables.arguments[2] != "valentine" or owner.current not in (238, 240):
            return capture(owner, victim, hits, side)
        if owner.holding or _read(owner, 0x338) != victim.actor or _read(victim, 0x334) != owner.actor:
            raise UnsupportedTransition("broken Operation point capture")
        if owner.current == 238:
            _install(scene, owner)
            expected = 239
        else:
            carrier = getattr(owner.spawn_objects, "operation", None)
            if not carrier or carrier.target is not victim:
                raise UnsupportedTransition("missing Operation carrier")
            carrier.recaptured()
            expected = 241
        _Point(scene, owner, victim, hits, side)
        if owner.current != expected:
            raise UnsupportedTransition("unexpected Operation successor")

    scene.capture, scene.native_contact = begin, check
    scene._operation = True
