"""Check pending horizontal and aerial displacement on original point actors."""

import importlib
import json
from pathlib import Path
import struct
import sys
import unittest

from filia_original import options

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_incoming_gap
import roster_roll_motion

runner = importlib.import_module("compare-roster")


def command(opponent, player, facing_right):
    direction = 1 if facing_right == (player == 1) else 2
    keys = [0] * 4 + [4, 4 | direction, 48 | direction] + [0] * 122
    return dict(character="painwheel", opponent=opponent, player=player, gap=780,
                facing_right=facing_right, frames=[(k, 0) if player == 1 else (0, k) for k in keys])


class RollMotion(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        a = cls.args
        runner.init_oracle(a.exe, a.dump, a.data, a.modules, True)
        cls.game = runner.oracle
        roster_incoming_gap.configure(cls.game)
        roster_roll_motion.configure(cls.game)

    def test_selector(self):
        trial = command("filia", 2, False)
        self.assertTrue(roster_roll_motion.affects(trial, [{"move": 21, "p2_move": 239}]))
        self.assertFalse(roster_roll_motion.affects(trial, [{"move": 239, "p2_move": 21}]))
        self.assertFalse(roster_roll_motion.affects(trial, [{"move": 21, "p2_move": 223}]))
        self.assertFalse(roster_roll_motion.affects(dict(character="filia")))

    def test_airborne_displacement(self):
        from roster_inventory import ROOT
        cases = {case["id"]: case for case in map(json.loads, (
            ROOT / "build/roster-full37/marie/inputs.jsonl").read_bytes().splitlines())}
        for opponent, starting, heavy in (("marie", 313.5, 273.0), ("filia", 351.5, 329.0)):
            for label, tick, initial, result, dx in (("j-mk", 26, starting, 324.5, 0),
                                                     ("j-hk", 35, heavy, 298.5, 100)):
                key = f"marie.vs-{opponent}.p1.{label}.close.r"
                rows = list(self.game.run_case(cases[key]))
                self.assertEqual(len(rows), len(cases[key]["frames"]))
                # The first pause step moves up on the mirror and down on Filia.
                self.assertEqual(rows[tick]["p2_y"], initial)
                self.assertEqual(rows[tick+1]["p2_y"], result)
                self.assertEqual(rows[tick+1]["p2_x"] - rows[tick]["p2_x"], dx)
                self.assertEqual(rows[tick+1]["p2_stop"], rows[tick]["p2_stop"]-1)
                self.assertEqual(rows[tick+2]["p2_y"], result)

    def test_displacement_from_actor_memory(self):
        from unicorn import UC_HOOK_CODE

        game = self.game
        cpu = getattr(game.native.cpu, "cpu", game.native.cpu)
        # The hook reads the actual point before and during the scene's
        # motion call. Each sample is independent of the published row.
        for enemy in ("painwheel", "filia"):
            for player, right, x, dx in ((1, True, 2280, -150), (1, False, 1470, 150),
                                         (2, True, 1500, 150), (2, False, 2250, -150)):
                rows, visits = [], []
                prefix = "p2_" if player == 1 else ""
                actor = game.native.entity + 0xA000 + (0x40000 if player == 1 else 0)

                def observe(raw, address, size, extra):
                    def value(offset):
                        return struct.unpack("<f", raw.mem_read(actor + offset, 4))[0]
                    visits.append((len(rows), address, value(0x2F4), value(0x328), value(0xD0)))

                # The aerial trial can populate this same native code
                # before the instruction observers have been attached.
                cpu.ctl_flush_tb()
                handles = [cpu.hook_add(UC_HOOK_CODE, observe, begin=pc, end=pc)
                           for pc in (0x58E750, 0x58C828)]
                try:
                    rows.extend(game.run_case(command(enemy, player, right)))
                finally:
                    for h in handles:
                        cpu.hook_del(h)
                    cpu.ctl_flush_tb()
                self.assertEqual(visits, [(125, 0x58E750, x, dx, 20), (126, 0x58C828, x, dx, 19)])
                self.assertEqual([rows[i][prefix + "x"] for i in (125, 126, 127)], [x, x + dx, x + dx])
                self.assertEqual([rows[i][prefix + "stop"] for i in (125, 126, 127)], [20, 19, 18])
                self.assertEqual(rows[125][prefix + "life"], 13500)
                self.assertEqual(struct.unpack("<f", cpu.mem_read(actor + 0x328, 4))[0], 0)


if __name__ == "__main__":
    RollMotion.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
