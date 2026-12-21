"""Run the original Rush Hour camera with the actual FOIT flag conversion."""

import importlib
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from filia_original import options

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_rush_camera as rush

runner = importlib.import_module("compare-roster")


def drive(player):
    # P1 faces right and P2 faces left in these absolute-input probes.
    back = 2 if player == 1 else 1
    keys = [0] * 4 + [4, 4 | back, 48 | back] + [0] * 242
    return dict(character="double", opponent="filia", player=player, gap=780,
                facing_right=True, frames=[(k, 0) if player == 1 else (0, k) for k in keys])


class RushCamera(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        a = cls.args
        runner.init_oracle(a.exe, a.dump, a.data, a.modules, True)
        cls.game = runner.oracle
        rush.configure(cls.game)

    def test_native_loader_bits(self):
        for byte in range(256):
            self.assertEqual(rush._camera_bits(self.game.native, byte),
                             (byte & 8) << 2 | (byte & 2) << 5)

    def test_scope(self):
        self.assertTrue(rush.affects(drive(1), [{"move": 185}]))
        self.assertTrue(rush.affects(drive(2), [{"p2_move": 187}]))
        self.assertFalse(rush.affects(drive(2), [{"move": 185, "p2_move": 21}]))
        self.assertFalse(rush.affects(dict(character="filia")))

    def test_previous_focus_and_opponent_sample(self):
        for player, start, exit_x, return_x in ((1, 1500, 3037, 724.875), (2, 2280, 742, 3091.125)):
            case = drive(player)
            prefix = "" if player == 1 else "p2_"
            target = "p2_" if player == 1 else ""
            rows, saved = [], []
            for row in self.game.run_case(case):
                rows.append(row)
                manager, = self.game.spawn_scene
                view = manager.owner.viewport
                saved.append(view.get(view.base + (0x214 if player == 1 else 0x21C), "ii"))
            self.assertEqual({saved[i] for i in (100, 175, 198, 199, 223)}, {(start, 64)})
            self.assertEqual((rows[198][prefix + "move"], rows[198][prefix + "x"]), (186, exit_x))
            self.assertEqual((rows[199][prefix + "move"], rows[199][prefix + "x"]), (187, exit_x))
            self.assertEqual(rows[244][prefix + "x"], return_x)
            self.assertEqual(saved[245], (int(return_x), 64))
            # Before P1's update the other point's last published A0
            # came from its preceding scan. P2 sees P1's current scan.
            sampled = rows[242 if player == 1 else 243][target + "x"]
            self.assertEqual(return_x, sampled + (150 if player == 1 else -150))
            with patch.object(rush, "_camera_bits", return_value=0):
                ordinary = list(self.game.run_case(case))
            self.assertEqual(ordinary[:199], rows[:199])
            self.assertEqual(ordinary[199][prefix + "move"], 186)
            self.assertEqual(list(self.game.run_case(case)), rows)


if __name__ == "__main__":
    RushCamera.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
