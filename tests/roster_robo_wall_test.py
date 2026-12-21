"""Measure Robo-Fortune s.HK wallsplat timing on the live x86 actor."""

import importlib
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
import roster_robo_wall as wall

runner = importlib.import_module("compare-roster")


def trial(player, right, rival, cancel):
    frames = [[0, 0] for _ in range(143 if cancel else 155)]
    frames[4][player-1] = 256 if cancel else 512
    if cancel:
        frames[22][player-1] = 512
    return dict(character="robofortune", player=player, facing_right=right,
                opponent=rival, gap=95, frames=frames)


class RoboWall(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        cls.game = runner.oracle
        wall.configure(cls.game)

    def test_scope(self):
        case = trial(2, True, "filia", False)
        self.assertTrue(wall.affects(case, [dict(move=20, p2_move=115)]))
        self.assertFalse(wall.affects(case, [dict(move=115, p2_move=21)]))
        self.assertTrue(wall.affects(dict(case, primary_target=115), [dict(p2_move=21)]))
        self.assertFalse(wall.affects(dict(case, character="marie"), [dict(p2_move=115)]))
        self.assertTrue(wall.affects(dict(case, opponent="robofortune"),
                                     [dict(move=115, p2_move=21)]))

    def test_direct_and_cancel(self):
        # Final point X after 0049C7B0. For each opponent the second
        # coordinate is the medium kick cancel, with its longer launch.
        for player, right, mirror, filia in (
                (1, True, (2730, 2814), (2751, 2817)),
                (1, False, (1012, 930), (992, 927)),
                (2, True, (357, 275), (337, 272)),
                (2, False, (3385, 3469), (3406, 3472))):
            for rival, xs in (("robofortune", mirror), ("filia", filia)):
                for cancel in (False, True):
                    with self.subTest(player=player, right=right, rival=rival, cancel=cancel):
                        self.check_wall(trial(player, right, rival, cancel), xs[int(cancel)], cancel)

    def check_wall(self, case, x, cancel):
        from unicorn import UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE, UC_MEM_WRITE
        from unicorn.x86_const import UC_X86_REG_EIP

        mirror = case["opponent"] == "robofortune"
        first = case["player"] == 1
        owner, target = ("", "p2_") if first else ("p2_", "")
        direction = 1 if first == case["facing_right"] else -1
        tick = 96 if cancel else 70 if mirror else 71
        flight, tripped = (314, 293) if mirror else (293, 272)
        height = 447.00006103515625 if mirror else 466.5 if cancel else 479.0
        correction = (4 if mirror else 2) - int(direction < 0) if cancel else 2 if mirror else 12
        scene = self.game.collision
        cpu = getattr(scene.cpu, "cpu", scene.cpu)
        create = scene.participants
        rows, events, hooks = [], [], []

        def participants(*args):
            pair = create(*args)
            victim = pair[1 if first else 0]

            def access(machine, kind, address, size, value, _):
                if size != 4 or not tick-1 <= len(rows) <= tick+1:
                    return
                ip = machine.reg_read(UC_X86_REG_EIP)
                data = (struct.pack("<I", value & 0xffffffff) if kind == UC_MEM_WRITE
                        else machine.mem_read(address, 4))
                events.append((len(rows), ip, address-victim.actor, struct.unpack("<f", data)[0]))

            for offset in (0x4c, 0xd0):
                address = victim.actor + offset
                hooks.append(cpu.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, access,
                                          begin=address, end=address+3))
            cpu.ctl_flush_tb()
            return pair

        try:
            with patch.object(scene, "participants", participants):
                rows.extend(self.game.run_case(case))
        finally:
            for hook in hooks:
                cpu.hook_del(hook)
            cpu.ctl_flush_tb()

        clip = 0x49c93f if direction > 0 else 0x49c985
        order = [(tick-1, clip, 0x4c, correction), (tick, 0x48c082, 0x4c, correction),
                 (tick, 0x48c22b, 0xd0, 20), (tick, 0x58c3cc, 0x4c, 0),
                 (tick+1, 0x499a9e, 0xd0, 19)]
        for event in order:
            self.assertIn(event, events)
        indices = [events.index(event) for event in order]
        self.assertEqual(indices, sorted(indices))
        self.assertEqual(rows[tick-2][target+"x"] + direction*(40-correction), x)
        self.assertEqual(rows[tick-1][target+"move"], flight)
        self.assertEqual(rows[tick-1][target+"vx"], 40*direction)
        self.assertEqual(rows[tick][owner+"active"], 0)
        for elapsed, row in enumerate(rows[tick:tick+21]):
            self.assertEqual((row[target+"x"], row[target+"y"]), (x, height))
            self.assertEqual((row[target+"move"], row[target+"stop"]), (tripped, 20-elapsed))
            self.assertEqual((row[target+"vx"], row[target+"vy"]), (-2*direction, 0))
        for row in rows[tick-1:]:
            self.assertEqual(row[owner+"hits"], 2 if cancel else 1)
            self.assertEqual(row[target+"life"], 14025 if cancel else 14500)


if __name__ == "__main__":
    RoboWall.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
