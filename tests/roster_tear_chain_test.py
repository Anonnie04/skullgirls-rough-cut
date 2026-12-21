"""Exercise native hit tests and linked ignition independently of the C++ host."""

import importlib
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from peacock_projectiles import Shot
import roster_tear_chain as chain

runner = importlib.import_module("compare-roster")


def rapid(button=128, *, player=1, right=True, opponent="parasoul", length=279):
    back = 1 if right == (player == 1) else 2
    masks = [0] * length
    masks[4:7] = [4, 4 | back, button | back]
    for tick in range(9, 97, 3):
        masks[tick] = button
    frames = [(m, 0) if player == 1 else (0, m) for m in masks]
    return dict(character="parasoul", opponent=opponent, player=player,
                facing_right=right, gap=400, frames=frames, meter=[500, 500])


class TearChain(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        cls.game = runner.oracle

    def replay(self, case, shift=None):
        rows, strikes, poses, links = [], [], {}, []
        native = chain._strike
        ordinary = Shot.enter

        def enter(body, move):
            if body.child == 34 and move in (4, 11):
                links.append((len(rows), body.current, move))
            ordinary(body, move)

        def observe(tick, side, objects):
            self.assertEqual(side, case["player"] - 1)
            poses[tick] = [c["move"] for c in objects if c["child"] == 34]

        def strike(scene, source, target):
            if shift is not None and not strikes:
                target.x = shift
                self.assertEqual(scene.world(source, 0)[0], (104, 55, 1730, 1872))
                self.assertEqual(scene.world(target, 1)[0], (239, 64, shift - 75, shift + 75))
            self.assertEqual(int(target.slot(0x8f)), 0x1a)
            contact = native(scene, source, target)
            strikes.append((len(rows), source.current, target.current, contact))
            if contact is not None:
                read = scene.cpu.mem_read
                self.assertEqual(read(target.actor + 0x366, 1)[0], 0x45)
                self.assertEqual(struct.unpack("<I", read(source.actor + 0xbc, 4))[0], 2111428354)
                self.assertEqual(struct.unpack("<I", read(target.actor + 0x2e0, 4))[0], source.actor)
                self.assertEqual((target.slot(6), target.slot(7), target.slot(0x34)), (0, 0, 0))
            return contact

        with patch.object(chain, "_strike", strike), patch.object(Shot, "enter", enter), \
                patch.object(self.game.collision, "_roster_projectiles", observe):
            rows.extend(self.game.run_case(case))
        self.assertEqual(len(rows), len(case["frames"]))
        self.assertEqual(links, [(t + 1, start, {9: 11, 2: 4}[start])
                                 for t, _, start, hit in strikes if hit is not None])
        return rows, strikes, poses

    def test_chain_reaches_point_on_successive_ticks(self):
        for player, opponent in ((1, "parasoul"), (2, "filia")):
            with self.subTest(player=player):
                rows, strikes, poses = self.replay(rapid(player=player, opponent=opponent))
                self.assertEqual([s[:3] for s in strikes], [(176, 13, 9)] * 2)
                self.assertEqual(poses[176].count(9), 2)
                self.assertEqual(poses[177], [13, 12, 12])
                self.assertEqual(poses[187], [13, 13, 13])
                source, target = ("", "p2_") if player == 1 else ("p2_", "")
                hits = source + "hits"
                self.assertEqual([(t, row[hits], row[target+"life"], row[target+"stop"])
                                  for t, row in enumerate(rows) if t and row[hits] != rows[t-1][hits]],
                                 [(176, 1, 15100, 7), (187, 2, 14500, 8), (188, 3, 13900, 8)])

    def test_air_detonations_without_a_second_point_hit(self):
        rows, strikes, poses = self.replay(rapid(256))
        self.assertEqual(strikes, [(186, 8, 2, (2020, 606)), (186, 8, 2, (1997, 606))])
        self.assertEqual(poses[187], [8, 6, 6])
        self.assertEqual((rows[-1]["hits"], rows[-1]["p2_life"]), (1, 15100))

    def test_native_bounds_have_inclusive_edges(self):
        # Shift only the first recipient at the actual collision boundary.
        # The second unmodified recipient remains independently hittable.
        for x, expected in ((1946, (1871, 84)), (1947, (1872, 84)), (1948, None)):
            with self.subTest(x=x):
                _, strikes, poses = self.replay(rapid(length=178), shift=x)
                self.assertEqual(strikes, [(176, 13, 9, expected), (176, 13, 9, (1785, 138))])
                self.assertEqual(poses[177].count(12), 1 + int(expected is not None))

    def test_cache_scope(self):
        case = dict(character="parasoul", player=2)
        self.assertTrue(chain.affects(case, []))
        self.assertTrue(chain.affects(case, [dict(p2_move=209)]))
        self.assertTrue(chain.affects(dict(case, expected_move=210), [dict(p2_move=20)]))
        self.assertFalse(chain.affects(case, [dict(p2_move=224)]))
        self.assertFalse(chain.affects(dict(case, character="peacock"), [dict(p2_move=209)]))


if __name__ == "__main__":
    TearChain.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
