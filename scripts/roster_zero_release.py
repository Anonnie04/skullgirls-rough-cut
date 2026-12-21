"""Run the original zero-selector release on Big Band's j.ThrowRecovery."""

import struct

from filia_reference import UnsupportedTransition


CHARACTERS = frozenset({"bigband"})


def affects(case, frames=None, reason=None):
    """Refresh explicit throw attempts, plus grabs seen on incidental routes."""
    if case.get("character") not in CHARACTERS:
        return False
    if not frames or case.get("category") == "throw":
        return True
    return any(row.get("holding") or row.get("p2_holding") for row in frames)


def _unlink(link):
    from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_ESI,
                                  UC_X86_REG_ESP, UC_X86_REG_XMM4)

    owner, victim, native = link.owner, link.target, link.native
    cpu = native.cpu
    target, = struct.unpack("<I", cpu.mem_read(owner.actor + 0x338, 4))
    carrier, = struct.unpack("<I", cpu.mem_read(victim.actor + 0x334, 4))
    if target != victim.actor or carrier != owner.actor:
        raise UnsupportedTransition("incomplete link at zero throw selector")
    previous = cpu.mem_read(victim.actor + 0x3A4, 4)
    native.put(owner.actor + 0x2FC, "ii", int(owner.x), int(owner.y + native.floor))
    native.put(owner.actor + 0x346, "H", owner.support)
    cpu.reg_write(UC_X86_REG_ESI, owner.actor)
    cpu.reg_write(UC_X86_REG_EBP, native.stack)
    cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x400)
    cpu.reg_write(UC_X86_REG_XMM4, 0)
    native.run(0x49BA6C, 0x49BB7D)
    # Leave the movement routine's shared end address intact. Resume
    # after 0049BB7D's load and null check using the validated pointer.
    # Zero branches directly to 0049BBED and the original 00497850.
    cpu.reg_write(UC_X86_REG_ECX, target)
    native.run(0x49BB87, 0x49BBF3)
    if any(cpu.mem_read(owner.actor + 0x338, 4)) or any(cpu.mem_read(victim.actor + 0x334, 4)):
        raise UnsupportedTransition("zero throw selector did not release both links")
    if cpu.mem_read(victim.actor + 0x3A4, 4) != previous:
        raise UnsupportedTransition("unexpected record change at zero throw selector")
    owner.holding = None
    owner.set(9, 0)
    owner.body = victim.body = None
    # 00497850 already committed the victim once. Only the owner remains.
    link.call(0x49C7B0, owner.actor)
    for point in (owner, victim):
        point.x, y = struct.unpack("<ff", cpu.mem_read(point.actor + 0x2F4, 8))
        point.y = y - native.floor
        point.support, = struct.unpack("<H", cpu.mem_read(point.actor + 0x346, 2))
        point.sign = int(point.slot(0x38))
        if point.sign not in (-1, 1):
            raise UnsupportedTransition("invalid facing at zero throw selector")
        point.right = point.sign > 0


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_zero_release", False):
        return
    capture = scene.capture

    def begin(owner, victim, hits, side):
        capture(owner, victim, hits, side)
        link = owner.holding
        if link is None or owner.tables.arguments[2] not in CHARACTERS:
            return
        attached = link.attach

        def attach(*, defer):
            if defer or owner.move["name"] != "j.ThrowRecovery" or owner.slot(0x6F) != 0:
                return attached(defer=defer)
            _unlink(link)

        link.attach = attach

    scene.capture = begin
    scene._zero_release = True
