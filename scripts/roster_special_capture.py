"""Extend paired point capture only after the original 004A0F82 handoff."""

from functools import partial
import re
import struct

from filia_reference import UnsupportedTransition, _Throw


# The first move is the source at the native capture hook. The second
# must be selected by its own links on the same-tick rescan.
_ROUTES = {
    "umbrella": (143, "s.HK_Loop", 144, "s.HK_Grabbed"),
    "beowulf": (229, "s.RushGrab", 230, "s.RushGrab_Catch"),
    "eliza": (243, "s.Sek_SuperLunge", 247, "Sek_SuperLunge_Hit"),
}
CHARACTERS = frozenset(_ROUTES)


def affects(case, frames, reason):
    """Only these formerly rejected capture handoffs can reach the new code."""
    route = _ROUTES.get(case.get("character"))
    if not route or not reason:
        return False
    stop = re.fullmatch(r"tick \d+, capture in (.+)", reason)
    return bool(stop and stop[1] == route[1])


def _pointer(point, offset):
    return struct.unpack("<I", point.native.cpu.mem_read(point.actor + offset, 4))[0]


def _edges(point, select):
    # The camera publishes the viewport at each scan. Beowulf 230 and
    # 267 read the raw edges, rather than the fighter movement limits.
    from unicorn.x86_const import UC_X86_REG_EDI
    if point.holding:
        point.native.cpu.reg_write(UC_X86_REG_EDI, point.actor)
        point.native.run(0x498423, 0x498456)
    return select()


def _umbrella_frame(owner, target, scene, ordinary, frame, *, variant=False):
    if frame["spawns"]:
        rest = []
        for spawn in frame["spawns"]:
            if owner.current != 144 or spawn["child"] != 45:
                rest.append(spawn)
                continue
            manager = getattr(owner, "spawn_objects", None)
            if (not owner.holding or manager is None or manager.owner is not owner or
                    manager.target is not target or _pointer(owner, 0x338) != target.actor):
                raise UnsupportedTransition("missing special capture scene")
            # Delegate to the paired object queue. In particular FloorSplat_Hit
            # follows the captured actor and owns a separate strike clock.
            child = manager.spawn(owner, spawn)
            if child is None or _pointer(child, 0x2e0) != target.actor:
                raise UnsupportedTransition("missing captured target on special helper")
        frame = dict(frame, spawns=rest)
    if owner.current == 144 and not variant:
        # 004971F0 reads sprite index 1 of the actual record, including
        # a null pointer for a marker. Install it before script dispatch.
        pose = frame["sprites"][1]
        if pose == 1:
            raise UnsupportedTransition("unexpected hidden sprite in special capture")
        sprite = scene.sprite(owner.tables, pose) if pose else 0
        owner.native.put(scene.native_frame(owner) + 4, "I", sprite)
    return ordinary(frame, variant=variant)


class _Special(_Throw):
    def tick(self, keys):
        if self.owner.holding:
            return super().tick(keys)
        # 0058C0A1 saves the victim before the owner advances. On unlink
        # 0058C103 or 0058C1A8 still visits this unfrozen body. Its new
        # floorbounce category is visible to child 45 in this very pass.
        victim = self.target
        if (self.owner.tables.arguments[2] != "umbrella" or self.owner.current != 144 or
                victim.slot(0x0a) or victim.slot(0x34) or victim.slot(0x3a) or
                self.scene.cpu.mem_read(victim.actor + 0x340, 1)[0]):
            raise UnsupportedTransition("unexpected special capture release")
        victim.advance(keys)


def configure(oracle):
    """Install after roster_spawn_stage and the ordinary throw adapters."""
    scene = oracle.collision
    if getattr(scene, "_special_capture", False):
        return
    previous = scene.capture

    def capture(owner, target, hits, side):
        name = owner.tables.arguments[2]
        route = _ROUTES.get(name)
        if not route or owner.current != route[0] or owner.move["name"] != route[1]:
            return previous(owner, target, hits, side)
        if (owner.holding or target.holding or _pointer(owner, 0x338) != target.actor or
                _pointer(target, 0x334) != owner.actor):
            raise UnsupportedTransition("unlinked special capture")
        if name == "beowulf":
            owner.select = partial(_edges, owner, owner.select)
        if name == "umbrella":
            owner.apply_frame = partial(_umbrella_frame, owner, target, scene, owner.apply_frame)
        # _Throw verifies the victim definition and runs the original
        # selector. Eliza unlinks within this very first rescan.
        _Special(scene, owner, target, hits, side)
        if owner.current != route[2] or owner.move["name"] != route[3]:
            raise UnsupportedTransition("unexpected special capture successor")

    scene.capture = capture
    scene._special_capture = True
