"""Independent original scene visits after a grounded reserve releases a victim."""

from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from filia_original import options
from roster_fast import FastRosterReference
import roster_reserve_recovery as reserve


class _Released(Exception):
    """Stop the Python replay before moving beyond the observed release tick."""


class ReserveRelease(unittest.TestCase):
    args, _ = options([])

    def test_release_order(self):
        a = self.args
        self.oracle = FastRosterReference(a.exe, a.dump, a.data, a.modules)
        self.oracle.native.set_floor(64)
        for slug, ordinal, target, tick, stop in (
                ("peacock", 20, 143, 101, 9), ("peacock", 23, 144, 101, 9),
                ("painwheel", 2, 142, 55, 9), ("painwheel", 5, 143, 57, 9),
                ("umbrella", 45, 182, 72, 3), ("umbrella", 48, 183, 72, 3)):
            for side, rival in ((0, slug), (1, "filia")):
                with self.subTest(character=slug, ordinal=ordinal, player=side + 1):
                    name = self.oracle.table(slug).moves[target]["name"]
                    behind = 725 if name == "s.Throw_Back" else 215
                    self.check_visit(dict(character=slug, opponent=rival, player=side + 1, right=side == 0,
                                          ordinal=ordinal, target=target, probe="throw", gap=95,
                                          behind=behind, defense=-1, intent="grab"), tick, stop)

    def check_visit(self, case, tick, pause):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EDI,
                                       UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP)

        game = self.oracle
        native, scene = game.native, game.collision
        raw, bp = native.cpu.cpu, native.stack
        create, freeze = reserve._actors, scene.freeze
        owner = lead = victim = states = observed = None
        rows = []

        def snapshot():
            return [bytes(raw.mem_read(p.actor, 0x400)) for p in (owner, lead, victim)]

        def restore(data):
            for p, block in zip((owner, lead, victim), data, strict=True):
                raw.mem_write(p.actor, block)

        def actors(*args):
            nonlocal owner, lead, victim
            owner, source, lead, victim = create(*args)
            advance = owner.advance

            def step(mask):
                nonlocal states
                before, held = snapshot(), bool(owner.holding)
                row = advance(mask)
                if held and not owner.holding and victim.slot(0x34):
                    states = before, snapshot()
                return row

            owner.advance = step
            return owner, source, lead, victim

        def frozen(actor, mask):
            nonlocal observed
            if states and actor is victim:
                self.assertEqual((len(rows), victim.slot(0x34)), (tick, pause))
                freeze(actor, mask)
                observed = victim.slot(0x34)
                raise _Released
            return freeze(actor, mask)

        with patch.object(reserve, "_actors", actors), patch.object(scene, "freeze", frozen):
            with self.assertRaises(_Released):
                reserve._run(game, case, {"frames": rows})
        self.assertEqual(observed, pause - 1)

        # The active points are already present when the reserve is
        # summoned. Enter at the reserve's own index. The original must
        # choose whether to visit the earlier victim via its saved link.
        roster = [lead, victim, owner] if case["player"] == 1 else [victim, lead, owner]
        table = native.entity + 0x82000
        previous = bytes(raw.mem_read(0xc6e0f8, 8))
        restore(states[0])
        native.put(table, "3I", *(p.actor for p in roster))
        native.put(0xc6e0f8, "II", table, table + 12)
        raw.mem_write(bp - 0x500, bytes(0x500))
        raw.mem_write(bp - 0xb4, bytes(victim.neutral * 2))
        raw.reg_write(UC_X86_REG_EBP, bp)
        raw.reg_write(UC_X86_REG_ESP, bp - 0x400)
        raw.reg_write(UC_X86_REG_ECX, table)
        raw.reg_write(UC_X86_REG_EDX, 2)
        raw.reg_write(UC_X86_REG_EDI, owner.viewport.base)
        native.put(bp - 0x178, "I", owner.viewport.base)
        native.put(bp - 0x128, "I", 2)
        visits, decrements = [], []

        def action(cpu, pc, size, unused):
            sp = cpu.reg_read(UC_X86_REG_ESP)
            actor, = struct.unpack("<I", cpu.mem_read(sp, 4))
            visits.append((pc, actor))
            if actor == owner.actor:
                # Replace the owner call only, using the measured
                # pre/post states. Run the entire native victim callback.
                restore(states[1])
                cpu.reg_write(UC_X86_REG_ESP, sp + 20)
                cpu.reg_write(UC_X86_REG_EIP, pc + size)

        def subtract(cpu, pc, size, unused):
            decrements.append((cpu.reg_read(UC_X86_REG_EDI), victim.slot(0x34)))

        raw.ctl_flush_tb()
        hooks = [raw.hook_add(UC_HOOK_CODE, action, begin=pc, end=pc) for pc in (0x58c103, 0x58c1a8)]
        hooks.append(raw.hook_add(UC_HOOK_CODE, subtract, begin=0x499a9e, end=0x499a9e))
        try:
            native.run(0x58c040, 0x498f2c)
        finally:
            for hook in hooks:
                raw.hook_del(hook)
            raw.mem_write(0xc6e0f8, previous)
            native.put(0, "I", 0)
            raw.ctl_flush_tb()
        self.assertEqual(visits, [(0x58c103, owner.actor), (0x58c1a8, victim.actor)])
        self.assertEqual(decrements, [(victim.actor, pause)])
        self.assertEqual(victim.slot(0x34), observed)


if __name__ == "__main__":
    ReserveRelease.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
