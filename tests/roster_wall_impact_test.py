"""Follow the released victim's correction, link scan and wall stop in x86."""

import importlib
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
import roster_wall_impact as wall


runner = importlib.import_module("compare-roster")


def trial(player, right, rival):
    frames = [(0, 0)] * 177
    frames[4:8] = [(8, 8)] * 4
    frames[12] = (144, 0) if player == 1 else (0, 144)
    return dict(character="marie", player=player, facing_right=right,
                opponent=rival, gap=95, frames=frames)


class WallImpact(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        cls.game = runner.oracle
        wall.configure(cls.game)

    def test_motion_and_timer(self):
        # Measured stage X after the final flight step, before any impact.
        for side, right, mirror_x, filia_x in ((1, True, 2647, 2682), (1, False, 1097, 1064),
                                               (2, True, 442, 409), (2, False, 3302, 3337)):
            for rival, x in (("marie", mirror_x), ("filia", filia_x)):
                with self.subTest(player=side, right=right, rival=rival):
                    self.check_impact(trial(side, right, rival), x)

    def check_impact(self, case, x):
        from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_MEM_WRITE
        from unicorn.x86_const import UC_X86_REG_EIP

        mirror = case["opponent"] == "marie"
        tick, y, flight, tripped, pose = (155, 332, 320, 299, 658) if mirror else (156, 315, 293, 272, 757)
        p1 = case["player"] == 1
        direction = 1 if p1 == case["facing_right"] else -1
        correction = (3 if direction > 0 else 2) if mirror else 31
        prefix = "p2_" if p1 else ""
        scene = self.game.collision
        cpu = getattr(scene.cpu, "cpu", scene.cpu)
        create = scene.participants
        rows, events, hooks = [], [], []

        def observe(*args):
            pair = create(*args)
            victim = pair[1 if p1 else 0]
            for hook in hooks:
                cpu.hook_del(hook)
            hooks.clear()

            def access(machine, kind, address, size, value, _):
                if not tick-1 <= len(rows) <= tick+1 or size != 4:
                    return
                ip = machine.reg_read(UC_X86_REG_EIP)
                if kind == UC_MEM_WRITE:
                    number, = struct.unpack("<f", struct.pack("<I", value & 0xffffffff))
                else:
                    number, = struct.unpack("<f", machine.mem_read(address, 4))
                events.append((len(rows), ip, address - victim.actor, number))

            for offset in (0x4c, 0xd0):
                address = victim.actor + offset
                hooks.append(cpu.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, access,
                                          begin=address, end=address + 3))
            # Discard translations created before these memory watches.
            cpu.ctl_flush_tb()
            return pair

        try:
            with patch.object(scene, "participants", observe):
                rows.extend(self.game.run_case(case))
        finally:
            for hook in hooks:
                cpu.hook_del(hook)
            cpu.ctl_flush_tb()

        self.assertEqual(len(rows), len(case["frames"]))
        self.assertEqual(rows[tick-2][prefix+"x"] + direction*(62-correction), x)
        self.assertEqual(rows[tick-1][prefix+"move"], flight)
        self.assertEqual(rows[tick-1][prefix+"vx"], 62*direction)
        # One and the same actor gets the clip, reads it in the command
        # predicate, writes the timer and only then clears the correction.
        clip = 0x49c93f if direction > 0 else 0x49c985
        order = [(tick-1, clip, 0x4c, correction), (tick, 0x48c082, 0x4c, correction),
                 (tick, 0x48c22b, 0xd0, 20), (tick, 0x58c3cc, 0x4c, 0),
                 (tick+1, 0x499a9e, 0xd0, 19)]
        for event in order:
            self.assertIn(event, events)
        indices = [events.index(event) for event in order]
        self.assertEqual(indices, sorted(indices))
        for row in rows[tick-1:]:
            self.assertEqual((row[prefix+"x"], row[prefix+"y"]), (x, y))
        for elapsed, row in enumerate(rows[tick:]):
            self.assertEqual(row[prefix+"stop"], max(0, 20-elapsed))
            self.assertEqual((row[prefix+"move"], row[prefix+"record"], row[prefix+"pose"]),
                             (tripped, 1, pose))
            self.assertEqual(row[prefix+"ticks_left"], 2 if elapsed <= 20 else 1)
            self.assertEqual((row[prefix+"vx"], row[prefix+"vy"]), (-2*direction, 0))

    def test_cache_scope(self):
        case = dict(character="marie", player=2)
        self.assertTrue(wall.affects(case, [dict(move=20, p2_move=149)]))
        self.assertTrue(wall.affects(dict(case, primary_target=147), [dict(p2_move=21)]))
        self.assertFalse(wall.affects(case, [dict(move=149, p2_move=138)]))
        self.assertFalse(wall.affects(dict(case, character="umbrella"), [dict(p2_move=149)]))


if __name__ == "__main__":
    WallImpact.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
