"""Exercise original Umbrella release scheduling through the victim's actor callback."""

import importlib
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
import roster_release_stop as release

runner = importlib.import_module("compare-roster")


def case(side, air, rival):
    keys = [(0, 0)] * 84
    if air:
        keys[4:8] = [(8, 8)] * 4
    keys[12 if air else 4] = (144, 0) if side == 1 else (0, 144)
    return dict(character="umbrella", opponent=rival, player=side,
                facing_right=True, gap=95, frames=keys)


class ReleaseStop(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        cls.game = runner.oracle

    def test_release(self):
        for side, rival in ((1, "umbrella"), (2, "filia")):
            for air in (False, True):
                with self.subTest(side=side, air=air):
                    self.check_release(case(side, air, rival), 72 if air else 76)

    def check_release(self, trial, index):
        scene = self.game.collision
        native = self.game.native
        rows, snapshots, points = [], [], []
        create, freeze = scene.participants, scene.freeze
        side = trial["player"] - 1

        def snapshot():
            return [bytes(scene.cpu.mem_read(p.actor, 0x400)) for p in points]

        def participants(*args):
            points.extend(create(*args))
            return tuple(points)

        def frozen(body, keys):
            if len(rows) == index and body is points[1-side]:
                self.assertEqual((body.slot(0x34), body.slot(0x35)), (3, 120))
                snapshots.append(snapshot())
            return freeze(body, keys)

        with patch.object(scene, "participants", participants), patch.object(scene, "freeze", frozen):
            for row in self.game.run_case(trial):
                rows.append(row)
                if len(rows) == index:
                    self.assertTrue(points[side].holding)
                    snapshots.append(snapshot())
        self.assertEqual(len(snapshots), 2)
        target = "p2_" if side == 0 else ""
        self.assertEqual([r[target + "stop"] for r in rows[index:index+3]], [2, 1, 0])
        self.assertEqual([r[target + "record"] for r in rows[index:index+4]], [20, 20, 20, 45])
        self.check_scene(native, points, side, *snapshots)

    def check_scene(self, native, points, side, before, released):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EDI,
                                       UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP)

        owner, victim = points[side], points[1-side]
        cpu = native.cpu
        raw = getattr(cpu, "cpu", cpu)
        calls, subtractions = [], []

        def restore(snapshot):
            for body, data in zip(points, snapshot, strict=True):
                cpu.mem_write(body.actor, data)

        def action(uc, address, size, user):
            sp = uc.reg_read(UC_X86_REG_ESP)
            actor, = struct.unpack("<I", uc.mem_read(sp, 4))
            calls.append((address, actor))
            if actor == owner.actor:
                # Substitute only the measured owner action. Leave the
                # victim's entire call to 00589530 in the original image.
                restore(released)
                uc.reg_write(UC_X86_REG_ESP, sp + 20)
                uc.reg_write(UC_X86_REG_EIP, address + size)

        def subtract(uc, address, size, user):
            subtractions.append((uc.reg_read(UC_X86_REG_EDI), victim.slot(0x34)))

        restore(before)
        actors, bp = native.entity + 0x82000, native.stack
        native.put(actors, "II", points[0].actor, points[1].actor)
        native.put(0xc6e0f8, "II", actors, actors + 8)
        cpu.mem_write(bp - 0x500, bytes(0x500))
        cpu.mem_write(bp - 0xb4, bytes(victim.neutral * 2))
        cpu.reg_write(UC_X86_REG_EBP, bp)
        cpu.reg_write(UC_X86_REG_ESP, bp - 0x400)
        cpu.reg_write(UC_X86_REG_ECX, actors)
        cpu.reg_write(UC_X86_REG_EDX, 0)
        cpu.reg_write(UC_X86_REG_EDI, owner.viewport.base)
        native.put(bp - 0x178, "I", owner.viewport.base)
        # The continuous callback crosses multiple shorter replay blocks.
        # Isolate its instruction boundaries from the ordinary runner.
        raw.ctl_flush_tb()
        hooks = [raw.hook_add(UC_HOOK_CODE, action, begin=pc, end=pc) for pc in (0x58c103, 0x58c1a8)]
        hooks.append(raw.hook_add(UC_HOOK_CODE, subtract, begin=0x499a9e, end=0x499a9e))
        try:
            native.run(0x58c040, 0x498f2c)
        finally:
            for handle in hooks:
                raw.hook_del(handle)
            native.put(0, "I", 0)
            raw.ctl_flush_tb()
        self.assertEqual(calls, [(0x58c103, owner.actor), (0x58c1a8 if side else 0x58c103, victim.actor)])
        self.assertEqual(subtractions, [(victim.actor, 3)])
        self.assertEqual((victim.slot(0x34), victim.slot(0x35)), (2, 120))

    def test_cache_filter(self):
        trial = dict(character="umbrella", player=1)
        self.assertTrue(release.affects(trial, [dict(holding=1)]))
        self.assertTrue(release.affects(dict(trial, category="throw"), [dict(move=20)]))
        self.assertFalse(release.affects(trial, [dict(move=20)]))
        self.assertFalse(release.affects(dict(trial, character="peacock"), [dict(holding=1)]))


if __name__ == "__main__":
    ReleaseStop.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
