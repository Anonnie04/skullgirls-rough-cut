"""Commit pending vertical ground-trip offsets on the first frozen point tick."""

import struct

from filia_reference import UnsupportedTransition, _Projectile


_MOVES = {"annie": (207, 210, 211, 212), "bigband": (127,)}
CHARACTERS = frozenset(_MOVES)


def affects(case, frames=None, reason=None):
    name = case.get("character")
    if name not in CHARACTERS:
        return False
    if not frames:
        return True
    move = "move" if case.get("player") == 1 else "p2_move"
    return any(row.get(move) in _MOVES[name] for row in frames)


def _motion(point, start, end):
    from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_ESI, UC_X86_REG_ESP
    native = point.native
    native.cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x800)
    native.cpu.reg_write(UC_X86_REG_ECX, point.actor)
    native.cpu.reg_write(UC_X86_REG_EDX, 0)
    native.cpu.reg_write(UC_X86_REG_ESI, 0)
    native.run(start, end)


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_contact_motion", False):
        return
    strike, frozen = scene.native_contact, scene.freeze

    def contact(source, target):
        result = strike(source, target)
        if (result is not False or isinstance(source, _Projectile) or
                source.current not in _MOVES.get(source.tables.arguments[2], ()) or not target.slot(0xcb)):
            return result
        # North Knuckle's slam stages an airborne position correction.
        # The same 0058C810 live-body pass commits CA/CB during hitstop.
        if source.tables.arguments[2] == "annie" and source.current in (210, 211, 212):
            if target.support or target.slot(0x39) or target.holding or target.slot(0x34) <= 0:
                raise UnsupportedTransition("unexpected airborne slam displacement")
            target.pending_slam = (target.slot(0xca), target.slot(0xcb))
            return result
        if (target.move["name"] != "Hit_Tripped" or target.slot(0x34) <= 0 or
                target.slot(0x39) or target.slot(0xca) or target.slot(0xcb) <= 0 or
                not target.support or target.y or target.holding):
            raise UnsupportedTransition("unexpected ground-trip displacement")
        # This phase revisits late attachments. A detached point keeps
        # the response's CB request for the next ordinary movement pass.
        amount = target.slot(0xcb)
        _motion(target, 0x58e750, 0x58e7a1)
        if target.slot(0xcb) != amount:
            raise UnsupportedTransition("unexpected late motion on ground trip")
        target.pending_trip = amount
        return result

    def freeze(point, keys):
        frozen(point, keys)
        if getattr(point, "pending_slam", None):
            if (point.slot(0xca), point.slot(0xcb)) != point.pending_slam:
                raise UnsupportedTransition("slam displacement changed during freeze")
            _motion(point, 0x58c810, 0x58c82d)
            cpu = point.native.cpu
            point.x, y = struct.unpack("<ff", cpu.mem_read(point.actor + 0x2f4, 8))
            point.y = y - point.native.floor
            point.support, = struct.unpack("<H", cpu.mem_read(point.actor + 0x346, 2))
            if point.slot(0xca) or point.slot(0xcb):
                raise UnsupportedTransition("slam motion was not committed")
            point.pending_slam = None
        if not getattr(point, "pending_trip", None):
            return
        if point.slot(0x39) or point.slot(0xca) or point.slot(0xcb) != point.pending_trip:
            raise UnsupportedTransition("ground-trip motion changed during freeze")
        # The live-body pass visits frozen actors too. 0049C7B0 commits
        # the displacement, clears support and consumes CA/CB once.
        _motion(point, 0x58c810, 0x58c82d)
        cpu = point.native.cpu
        point.x, y = struct.unpack("<ff", cpu.mem_read(point.actor + 0x2f4, 8))
        point.y = y - point.native.floor
        point.support, = struct.unpack("<H", cpu.mem_read(point.actor + 0x346, 2))
        if point.slot(0xcb) or point.support or point.y != point.pending_trip:
            raise UnsupportedTransition("ground-trip motion was not committed")
        point.pending_trip = None

    scene.native_contact, scene.freeze = contact, freeze
    scene._contact_motion = True
