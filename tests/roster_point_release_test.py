"""Compare the release adapter with the original actor-list traversal."""

import importlib
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
import roster_point_release as release


runner = importlib.import_module("compare-roster")


def trial(name, side, rival, kind, ticks):
    frames = [(0, 0)] * ticks
    if kind == "air":
        frames[4:8] = [(8, 8)] * 4
    mask = 145 if kind == "back" else 144
    frames[12 if kind == "air" else 4] = (mask, 0) if side == 0 else (0, mask)
    return dict(character=name, opponent=rival, player=side+1, gap=95,
                facing_right=side == 0, frames=frames)


class PointRelease(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        cls.game = runner.oracle
        release.configure(cls.game)

    def test_original_release_order(self):
        for name, kind, move, tick, pause, stun in (
                ("peacock", "forward", 150, 105, 9, 0),
                ("painwheel", "forward", 150, 61, 9, 0),
                ("painwheel", "back", 150, 59, 9, 0),
                ("painwheel", "air", 164, 51, 9, 0),
                ("marie", "back", 140, 75, 3, 0),
                ("valentine", "air", 163, 147, 13, 5)):
            for side, rival in ((0, name), (1, "filia")):
                with self.subTest(name=name, kind=kind, side=side, rival=rival):
                    case = trial(name, side, rival, kind, tick + 1)
                    self.check_visit(case, side, move, tick, pause, stun)

    def check_visit(self, case, side, move, tick, pause, stun):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EDI,
                                       UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP)
        scene, native = self.game.collision, self.game.native
        cpu, bp = native.cpu, native.stack
        raw = getattr(cpu, "cpu", cpu)
        original, frozen = scene.participants, scene.freeze
        points, snapshots, rows = [], [], []

        def participants(*args):
            points[:] = original(*args)
            return tuple(points)

        def snapshot():
            return [bytes(cpu.mem_read(p.actor, 0x400)) for p in points]

        def freeze(point, keys):
            if len(rows) == tick and point is points[1-side]:
                self.assertFalse(points[side].holding)
                self.assertEqual((points[side].current, point.slot(0x34), point.slot(0x35)),
                                 (move, pause, stun))
                snapshots.append(snapshot())
            return frozen(point, keys)

        with patch.object(scene, "participants", participants), patch.object(scene, "freeze", freeze):
            for row in self.game.run_case(case):
                rows.append(row)
                if len(rows) == tick:
                    self.assertTrue(points[side].holding)
                    snapshots.append(snapshot())
        self.assertEqual(len(snapshots), 2)
        target = "p2_" if side == 0 else ""
        expected = rows[tick][target + "stop"]
        self.assertEqual(expected, pause-1)
        owner, victim = points[side], points[1-side]
        calls, subtractions = [], []

        def restore(bodies):
            for point, body in zip(points, bodies, strict=True):
                cpu.mem_write(point.actor, body)

        def action(uc, address, size, _):
            sp = uc.reg_read(UC_X86_REG_ESP)
            actor, = struct.unpack("<I", uc.mem_read(sp, 4))
            calls.append((address, actor))
            if actor == owner.actor:
                # Substitute only the measured owner action. The stage
                # chooses the victim visit and runs its entire callback.
                restore(snapshots[1])
                uc.reg_write(UC_X86_REG_ESP, sp + 20)
                uc.reg_write(UC_X86_REG_EIP, address + size)

        def subtract(uc, address, size, _):
            subtractions.append((uc.reg_read(UC_X86_REG_EDI), victim.slot(0x34)))

        restore(snapshots[0])
        actors = native.entity + 0x82000
        previous = bytes(cpu.mem_read(0xc6e0f8, 8))
        native.put(actors, "II", points[0].actor, points[1].actor)
        native.put(0xc6e0f8, "II", actors, actors+8)
        cpu.mem_write(bp-0x500, bytes(0x500))
        cpu.mem_write(bp-0xb4, bytes(victim.neutral * 2))
        cpu.reg_write(UC_X86_REG_EBP, bp)
        cpu.reg_write(UC_X86_REG_ESP, bp-0x400)
        cpu.reg_write(UC_X86_REG_ECX, actors)
        cpu.reg_write(UC_X86_REG_EDX, 0)
        cpu.reg_write(UC_X86_REG_EDI, owner.viewport.base)
        native.put(bp-0x178, "I", owner.viewport.base)
        raw.ctl_flush_tb()
        hooks = [raw.hook_add(UC_HOOK_CODE, action, begin=pc, end=pc) for pc in (0x58c103, 0x58c1a8)]
        hooks.append(raw.hook_add(UC_HOOK_CODE, subtract, begin=0x499a9e, end=0x499a9e))
        try:
            native.run(0x58c040, 0x498f2c)
        finally:
            for hook in hooks:
                raw.hook_del(hook)
            cpu.mem_write(0xc6e0f8, previous)
            native.put(0, "I", 0)
            raw.ctl_flush_tb()
        self.assertEqual(calls, [(0x58c103, owner.actor), (0x58c1a8 if side else 0x58c103, victim.actor)])
        self.assertEqual(subtractions, [(victim.actor, pause)])
        self.assertEqual((victim.slot(0x34), victim.slot(0x35)), (expected, stun))

    def test_scope(self):
        case = dict(character="peacock")
        self.assertTrue(release.affects(dict(case, category="throw"), [dict(move=20)]))
        self.assertTrue(release.affects(case, [dict(p2_holding=1)]))
        self.assertFalse(release.affects(case, [dict(move=20)]))
        self.assertFalse(release.affects(dict(case, character="umbrella"), [dict(holding=1)]))


if __name__ == "__main__":
    PointRelease.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
