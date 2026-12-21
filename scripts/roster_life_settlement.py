"""Run the original life writeback for a point hit by Ms. Fortune's s.MP."""

from copy import copy

from filia_reference import UnsupportedTransition, _Projectile


CHARACTERS = frozenset(("msfortune",))
_STANDING_MP = 112


def affects(case, frames=None, reason=None):
    """Include declared commands, cancels and previously observed selectors."""
    if case.get("character") not in CHARACTERS:
        return False
    if not frames or any(case.get(k) == _STANDING_MP for k in
                         ("primary_target", "expected_move", "source", "source_move")):
        return True
    side = "move" if case["player"] == 1 else "p2_move"
    return any(row.get(side) == _STANDING_MP or case["opponent"] == "msfortune" and
               row.get("p2_move" if side == "move" else "move") == _STANDING_MP for row in frames)


def _finish_record(native, target):
    from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_ESI,
                                   UC_X86_REG_ESP, UC_X86_REG_FPCW)

    cpu = native.cpu
    if cpu.reg_read(UC_X86_REG_ECX) != target.actor or target.holding:
        raise UnsupportedTransition("unexpected recipient for point life settlement")
    # FUN_0049a7f0 stores both life layers before checking stance and
    # calling 004984B0. This span includes that call exactly once and
    # stops before visual requests and the next immediate command scan.
    cpu.reg_write(UC_X86_REG_ESI, target.actor)
    cpu.reg_write(UC_X86_REG_EBP, native.stack)
    cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x800)
    cpu.reg_write(UC_X86_REG_FPCW, 0x37F)
    native.run(0x49B5D4, 0x49B650)


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_life_settlement", False):
        return
    strike = scene.native_contact

    def contact(source, target):
        if (isinstance(source, _Projectile) or source.current != _STANDING_MP or
                source.tables.arguments[2] not in CHARACTERS):
            return strike(source, target)
        # Scope the call substitution to this one recipient. The original
        # engine and the other point can share a CPU and scratch memory.
        native = target.native
        local = copy(native)

        def run(start, end):
            if (start == 0x4984B0 and end == native.stop and target.incoming is None and
                    target.move["name"] == "s.Hit"):
                return _finish_record(native, target)
            return native.run(start, end)

        local.run = run
        target.native = local
        try:
            return strike(source, target)
        finally:
            target.native = native

    scene.native_contact = contact
    scene._life_settlement = True
