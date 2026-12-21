"""Exercise the original actor queue on Operation's detached toss helper."""

import importlib
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
import roster_operation
from roster_spawn_scene import _read

runner = importlib.import_module("compare-roster")


def trial(side, rival):
    frames = [[0, 0] for _ in range(120)]
    for i, mask in enumerate((4, 6, 50) if side else (4, 5, 49), 4):
        frames[i][side] = mask
    return dict(character="valentine", opponent=rival, player=side + 1,
                gap=780, facing_right=True, frames=frames)


class OperationQueue(unittest.TestCase):
    args, _ = options([])

    def test_child_visit_after_recapture(self):
        for side, rival in ((0, "filia"), (1, "valentine")):
            with self.subTest(player=side + 1, opponent=rival):
                # Each probe exits inside the original update, before
                # the next selection. Use a fresh CPU for the next pair.
                a = self.args
                runner.init_oracle(a.exe, a.dump, a.data, a.modules, True)
                game = runner.oracle
                roster_operation.configure(game)
                self.check_visit(game, side, rival)

    def check_visit(self, game, side, rival):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBP, UC_X86_REG_ECX,
                                       UC_X86_REG_EDI, UC_X86_REG_EDX, UC_X86_REG_EIP,
                                       UC_X86_REG_ESI, UC_X86_REG_ESP)

        n = game.native
        cpu, bp = getattr(n.cpu, "cpu", n.cpu), n.stack
        rows, contacts = [], []

        def contact(raw, pc, size, data):
            # Geometry may come from the holder, but the native capture
            # call must transfer the real point, never the toss helper.
            reg = UC_X86_REG_EAX if pc == 0x49e5ec else UC_X86_REG_ECX
            contacts.append((len(rows), pc, raw.reg_read(reg)))

        hooks = [cpu.hook_add(UC_HOOK_CODE, contact, begin=pc, end=pc)
                 for pc in (0x49e5ec, 0x4a0f05)]
        try:
            rows.extend(game.run_case(trial(side, rival)))
        finally:
            for handle in hooks:
                cpu.hook_del(handle)
            cpu.ctl_flush_tb()

        manager = next(m for m in game.spawn_scene if m.side == side)
        owner, victim = manager.owner, manager.target
        child, = [h for h in manager.live if h.child == 24]
        self.assertIn((119, 0x49e5ec, child.actor), contacts)
        self.assertIn((119, 0x4a0f05, victim.actor), contacts)
        self.assertEqual((_read(owner, 0x338), _read(victim, 0x334)), (victim.actor, owner.actor))
        self.assertEqual((owner.current, owner.slot(0x34)), (241, 25))
        self.assertEqual((_read(child, 0x338), child.slot(9), child.slot(0x34)), (0, 0, 0))
        self.assertEqual(rows[-1][("p2_" if side else "") + "hits"], 2)

        # Enter the next queue visit at the helper's own index. Rebuild
        # the pointer vector from the paired fixture's live bodies. Keep
        # the actors, their timers, flags and capture pointers intact.
        points = [victim, owner] if side else [owner, victim]
        bodies = points + [h for m in game.spawn_scene for h in m.live]
        index = bodies.index(child)
        actors = n.entity + 0x82000
        n.put(actors, "I" * len(bodies), *(body.actor for body in bodies))
        n.put(0xc6e0f8, "II", actors, actors + 4 * len(bodies))
        cpu.mem_write(bp - 0x500, bytes(0x500))
        cpu.mem_write(bp - 0xb4, bytes(victim.neutral * 2))
        cpu.reg_write(UC_X86_REG_EBP, bp)
        cpu.reg_write(UC_X86_REG_ESP, bp - 0x400)
        cpu.reg_write(UC_X86_REG_ECX, actors)
        cpu.reg_write(UC_X86_REG_EDX, index)
        cpu.reg_write(UC_X86_REG_EDI, owner.viewport.base)
        n.put(bp - 0x178, "I", owner.viewport.base)
        n.put(bp - 0x128, "I", index)
        visits = []

        def observe(raw, pc, size, data):
            if pc == 0x58c103:
                sp = raw.reg_read(UC_X86_REG_ESP)
                actor, = struct.unpack("<I", raw.mem_read(sp, 4))
            else:
                actor = raw.reg_read(UC_X86_REG_ECX)
            visits.append((pc, actor))

        sites = (0x58c103, 0x58976c, 0x5897d7, 0x498ae0)
        hooks = [cpu.hook_add(UC_HOOK_CODE, observe, begin=pc, end=pc) for pc in sites]
        try:
            n.run(0x58c040, 0x498e88)
        finally:
            for handle in hooks:
                cpu.hook_del(handle)
        self.assertEqual(visits, [(pc, child.actor) for pc in sites])
        self.assertEqual(cpu.reg_read(UC_X86_REG_EIP), 0x498e88)
        self.assertEqual(cpu.reg_read(UC_X86_REG_ESI), child.actor)


if __name__ == "__main__":
    OperationQueue.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
