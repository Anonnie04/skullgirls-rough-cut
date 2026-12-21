"""Check the stage's original held-victim direction refresh independently."""

from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from roster_fast import FastRosterReference
import roster_reserve_camera as camera
import roster_reserve_recovery as fixture


class _Captured(Exception):
    """Stop after the thrower has attached the victim on the crossing tick."""


class HeldDirection(unittest.TestCase):
    args, _ = options([])

    def test_actor_queue(self):
        a = self.args
        self.game = FastRosterReference(a.exe, a.dump, a.data, a.modules)
        self.game.native.set_floor(64)
        for ordinal, target, behind in ((3, 150, 725), (6, 151, 215)):
            for side, rival in ((1, "eliza"), (2, "filia")):
                for right in (True, False):
                    c = dict(character="eliza", opponent=rival, player=side, right=right,
                             ordinal=ordinal, target=target, probe="throw", gap=95, behind=behind,
                             defense=20, intent="tech-last")
                    with self.subTest(ordinal=ordinal, side=side, right=right):
                        self.visit(c)

    def visit(self, case):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EDI,
                                       UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP)
        n = self.game.native
        raw, bp = n.cpu.cpu, n.stack
        ordinary = fixture._actors
        owner = lead = victim = snapshots = None
        result = {"frames": []}

        def snapshot():
            return [bytes(raw.mem_read(p.actor, 0x400)) for p in (owner, lead, victim)]

        def restore(data):
            for p, block in zip((owner, lead, victim), data, strict=True):
                raw.mem_write(p.actor, block)

        def actors(*args):
            nonlocal owner, lead, victim
            owner, source, lead, victim = ordinary(*args)
            advance = owner.advance

            def step(mask):
                nonlocal snapshots
                if len(result["frames"]) == 19 and owner.holding:
                    before = snapshot()
                    advance(mask)
                    snapshots = before, snapshot()
                    raise _Captured
                return advance(mask)

            owner.advance = step
            return owner, source, lead, victim

        with patch.object(fixture, "_actors", actors), self.assertRaises(_Captured):
            camera.measure(self.game, case, result)
        roster = [lead, victim, owner] if case["player"] == 1 else [victim, lead, owner]
        table = n.entity + 0x82000
        old = bytes(raw.mem_read(0xc6e0f8, 8))
        restore(snapshots[0])
        n.put(table, "3I", *(p.actor for p in roster))
        n.put(0xc6e0f8, "II", table, table+12)
        raw.mem_write(bp-0x500, bytes(0x500))
        raw.mem_write(bp-0xb4, bytes(victim.neutral*2))
        for reg, value in ((UC_X86_REG_EBP, bp), (UC_X86_REG_ESP, bp-0x400),
                           (UC_X86_REG_ECX, table), (UC_X86_REG_EDX, 2),
                           (UC_X86_REG_EDI, owner.viewport.base)):
            raw.reg_write(reg, value)
        n.put(bp-0x178, "I", owner.viewport.base)
        n.put(bp-0x128, "I", 2)
        visits, directions = [], []

        def observe(cpu, pc, size, unused):
            if pc in (0x4983da, 0x498423):
                directions.append((pc, cpu.reg_read(UC_X86_REG_EDI), victim.slot(0x18)))
                return
            sp = cpu.reg_read(UC_X86_REG_ESP)
            actor, = struct.unpack("<I", cpu.mem_read(sp, 4))
            visits.append((pc, actor))
            if actor == owner.actor:
                # Substitute only the measured owner call. The stage
                # must dispatch the attached victim and refresh its sign.
                restore(snapshots[1])
                cpu.reg_write(UC_X86_REG_ESP, sp+20)
                cpu.reg_write(UC_X86_REG_EIP, pc+size)

        raw.ctl_flush_tb()
        hooks = [raw.hook_add(UC_HOOK_CODE, observe, begin=pc, end=pc)
                 for pc in (0x58c103, 0x58c1a8, 0x4983da, 0x498423)]
        try:
            n.run(0x58c040, 0x498f2c)
        finally:
            for hook in hooks:
                raw.hook_del(hook)
            raw.mem_write(0xc6e0f8, old)
            n.put(0, "I", 0)
            raw.ctl_flush_tb()
        self.assertEqual(visits, [(0x58c103, owner.actor), (0x58c1a8, victim.actor)])
        initial = -1 if case["right"] else 1
        final = -initial if case["ordinal"] == 3 else initial
        self.assertEqual(directions[:2], [(0x4983da, victim.actor, initial),
                                          (0x498423, victim.actor, final)])


if __name__ == "__main__":
    HeldDirection.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
