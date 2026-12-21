"""Commit pending strike displacement on the victim's first hitstop scan."""

import struct

from filia_reference import UnsupportedTransition, _Projectile


_MOVES = {"painwheel": (239,), "eliza": (248,), "marie": (131, 133)}
CHARACTERS = frozenset(_MOVES)


def affects(case, frames=None, reason=None):
    name = case.get("character")
    if name not in CHARACTERS:
        return False
    if not frames or (name == "eliza" and reason and reason.endswith(", capture in s.Sek_SuperLunge")):
        return True
    fields = ("move", "p2_move") if case["opponent"] == name else (
        ("move",) if case["player"] == 1 else ("p2_move",))
    return any(row[k] in _MOVES[name] for row in frames for k in fields)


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
    if getattr(scene, "_roll_motion", False):
        return
    strike, frozen = scene.native_contact, scene.freeze

    def contact(source, target):
        result = strike(source, target)
        if (result is not False or isinstance(source, _Projectile) or
                source.current not in _MOVES.get(source.tables.arguments[2], ())):
            return result
        delta = target.slot(0xca), target.slot(0xcb)
        if not any(delta):
            return result
        aerial = source.tables.arguments[2] == "marie"
        if (target.slot(0x39) or target.slot(0x34) <= 0 or target.holding or
                (aerial and (target.support or target.y <= 0 or target.y + delta[1] <= 0)) or
                (not aerial and (delta[1] or target.y or not target.support))):
            raise UnsupportedTransition("unexpected strike displacement")
        # The hit script writes CA and CB after the scene has moved the live
        # points. The later attachment pass leaves a detached point alone.
        _motion(target, 0x58e750, 0x58e7a1)
        if (target.slot(0xca), target.slot(0xcb)) != delta:
            raise UnsupportedTransition("unexpected late horizontal strike motion")
        target.pending_roll = delta
        return result

    def freeze(point, keys):
        frozen(point, keys)
        delta = getattr(point, "pending_roll", None)
        if delta is None:
            return
        if point.slot(0x39) or (point.slot(0xca), point.slot(0xcb)) != delta:
            raise UnsupportedTransition("horizontal strike motion changed during freeze")
        # 0058C828 calls FUN_0049C7B0 even when the actor remains frozen.
        _motion(point, 0x58c810, 0x58c82d)
        cpu = point.native.cpu
        x, y = struct.unpack("<ff", cpu.mem_read(point.actor + 0x2f4, 8))
        support, = struct.unpack("<H", cpu.mem_read(point.actor + 0x346, 2))
        expected = struct.unpack("<ff", struct.pack("<ff", point.x + delta[0],
                                                   (point.y + point.native.floor) + delta[1]))
        if (point.slot(0xca) or point.slot(0xcb) or support != point.support or (x, y) != expected):
            raise UnsupportedTransition("unconfirmed strike motion")
        point.x, point.y = x, y - point.native.floor
        point.pending_roll = None

    scene.native_contact, scene.freeze = contact, freeze
    scene._roll_motion = True
