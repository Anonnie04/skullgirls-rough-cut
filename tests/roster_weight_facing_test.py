"""Verify live emitter orientation and the following native spike ball contacts."""

import importlib
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
import roster_weight_facing as weight

runner = importlib.import_module("compare-roster")


class WeightFacing(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        cls.game = runner.oracle

    def test_weight_turns_before_spawning(self):
        for side, opponent, first, count in ((1, "peacock", 420, 8), (2, "filia", 422, 7)):
            with self.subTest(side=side):
                back = 1 if side == 1 else 2
                inputs = [0]*4 + [128, 512, 32, 0, 32, 8] + [0]*125
                inputs += [4, 4 | back, 32 | back] + [32]*238
                frames = [(m, 0) if side == 1 else (0, m) for m in inputs + [0]*(631-len(inputs))]
                case = dict(character="peacock", opponent=opponent, player=side,
                            gap=490, facing_right=True, frames=frames)
                scene = self.game.collision
                handler = scene._spawn_contacts
                ordinary = handler.weight
                rows, delays, positions = [], [], []

                def emit(source, frame):
                    ordinary(source, frame)
                    child = source.batch.objects[-1]
                    self.assertEqual(len(rows), 412)
                    self.assertEqual(child.sign, source.slot(0x38))
                    self.assertEqual(child.sign, -source.sign)
                    self.assertEqual(child.right, child.sign == 1)
                    delays.append(child.slot(0xaf))

                def observe(tick, owner, actors):
                    if tick == 412:
                        positions.extend((c["x"], c["y"]) for c in actors if c["child"] == 39)

                with patch.object(handler, "weight", emit), patch.object(scene, "_roster_projectiles", observe):
                    rows.extend(self.game.run_case(case))
                self.assertEqual(len(rows), len(frames))
                self.assertEqual(delays, list(range(0, 56, 7)))
                self.assertEqual([y for x, y in positions], [1369] + [706]*7)
                if side == 1:
                    self.assertEqual([x for x, y in positions],
                                     [1926, 2088, 1834, 2251, 1927, 2189, 1913, 2136])
                hits, target = ("hits", "p2_") if side == 1 else ("p2_hits", "")
                self.assertEqual(rows[385][target + "vy"], 23)
                self.assertEqual(rows[first-1][hits], 1)
                self.assertEqual(rows[first][hits], 2)
                self.assertEqual(rows[first][target + "life"], 14000)
                self.assertEqual(rows[first][target + "stop"], 11)
                self.assertEqual(rows[first][target + "vx"], -8 if side == 1 else 8)
                self.assertEqual(rows[-1][hits], count)

    def test_cache_filter(self):
        case = dict(character="peacock", player=1)
        self.assertTrue(weight.affects(case, [dict(move=178)]))
        self.assertTrue(weight.affects(dict(case, expected_move=178), [dict(move=20)]))
        self.assertFalse(weight.affects(case, [dict(move=201)]))
        self.assertFalse(weight.affects(dict(case, character="parasoul"), [dict(move=178)]))


if __name__ == "__main__":
    WeightFacing.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
