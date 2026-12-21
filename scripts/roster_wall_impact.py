"""Keep the local camera correction on the victim of Marie's air throw."""

from copy import copy
import struct

from filia_reference import UnsupportedTransition


CHARACTERS = frozenset({"marie"})
_AIR_THROW = frozenset({147, 148, 149})


def affects(case, frames=None, reason=None):
    """Include attempts, escape controls and transitions into the throw."""
    if case.get("character") not in CHARACTERS:
        return False
    if not frames or any(case.get(k) in _AIR_THROW for k in
                         ("source", "source_move", "primary_target", "expected_move")):
        return True
    move = "move" if case.get("player") == 1 else "p2_move"
    return any(row.get(move) in _AIR_THROW for row in frames)


def _bind(victim):
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBP, UC_X86_REG_ECX,
                                   UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_MXCSR,
                                   UC_X86_REG_XMM4)

    # Isolate the step callback from the other point and any shared worker.
    victim.native = n = copy(victim.native)
    cpu, actor, stack = n.cpu, victim.actor, n.stack
    ordinary = n.step
    pending = False

    def read(offset, fmt):
        return struct.unpack("<" + fmt, cpu.mem_read(actor + offset, struct.calcsize("<" + fmt)))

    def step(x, y, vx, vy, offset, support, gravity, drag, mode, facing,
             displacement=(0, 0), *, collide=True, bounds=None):
        nonlocal pending
        flight = victim.move["name"] == "Wallsplat_Fly"
        if pending or flight:
            # The actor list clears 13 after the action scan and before
            # the stage motion pass. The preceding scan saw the old value.
            cpu.reg_write(UC_X86_REG_EAX, actor)
            n.run(0x58c3cc, 0x58c3d3)
            pending = False
        if not flight:
            return ordinary(x, y, vx, vy, offset, support, gravity, drag, mode, facing,
                            displacement, collide=collide, bounds=bounds)
        if (victim.holding or any(read(0x334, "II")) or victim.slot(0x39) or
                read(0x366, "B")[0] & 0x10 or not collide or
                (victim.x, victim.y, victim.slot(0x38)) != (x, y, facing) or
                read(0x328, "ff") != displacement):
            raise UnsupportedTransition("unexpected attached or inactive wallsplat victim")
        # original_floor.step uses a temporary body and returns position,
        # speed and support. Run these same stages on the released actor
        # so 0049C93F/0049C985 also update its 13 for the next link scan.
        n.put(actor + 0x2fc, "ii", int(x), int(y + n.floor))
        n.put(actor + 0x346, "H", int(support))
        cpu.reg_write(UC_X86_REG_ESI, actor)
        cpu.reg_write(UC_X86_REG_ESP, stack - 0x400)
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_XMM4, 0)
        cpu.reg_write(UC_X86_REG_MXCSR, 0x1f80)
        n.run(0x49ba6c, 0x49bb7d)
        cpu.reg_write(UC_X86_REG_ECX, actor)
        cpu.reg_write(UC_X86_REG_ESI, 0)
        n.run(0x58c810, 0x58c82d)
        pending = True
        x, y = read(0x2f4, "ff")
        return x, y - n.floor, victim.slot(0x9e), victim.slot(0x9f), read(0x346, "H")[0]

    n.step = step


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_wall_impact", False):
        return
    capture = scene.capture

    def on_capture(owner, victim, hits, side):
        capture(owner, victim, hits, side)
        if (owner.tables.arguments[2] in CHARACTERS and owner.move["name"] == "j.ThrowSuccess"
                and owner.holding and not getattr(victim, "_wall_impact", False)):
            _bind(victim)
            victim._wall_impact = True

    scene.capture = on_capture
    scene._wall_impact = True
