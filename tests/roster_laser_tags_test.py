"""Robo-Fortune laser spawners and category controls on the installed x86 code."""

import importlib
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
import roster_laser_tags as lasers
from roster_spawn_scene import _Body

runner = importlib.import_module("compare-roster")


class LaserTags(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        cls.game = runner.oracle

    def replay(self, button, gap=780, rival="robofortune", side=1, aerial=False):
        forward = 2 if side == 1 else 1
        inputs = [0]*4 + ([8]*4 + [0]*4 if aerial else []) + [4, 4 | forward, button | forward]
        frames = [(m, 0) if side == 1 else (0, m) for m in inputs + [0]*65]
        case = dict(character="robofortune", opponent=rival, player=side,
                    facing_right=True, gap=gap, frames=frames)
        rows = list(self.game.run_case(case))
        self.assertEqual(len(rows), len(frames))
        hits, life = ("hits", "p2_life") if side == 1 else ("p2_hits", "life")
        return [(i, row[life]) for i, row in enumerate(rows)
                if i and row[hits] != rows[i-1][hits]]

    def test_original_constructor(self):
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP

        # Run the original call site and base constructor in spare storage.
        native = self.game.native
        scratch = self.game.collision.scratch + 0x5000
        native.put(scratch + 0x2d0, "B", 0)
        native.cpu.reg_write(UC_X86_REG_ECX, scratch)
        native.cpu.reg_write(UC_X86_REG_ESP, native.stack)
        native.run(0x495fac, 0x495fb3)
        self.assertEqual(native.cpu.mem_read(scratch + 0x2d0, 1)[0], 1)

    def test_native_spawner_category(self):
        ordinary, observed = _Body.select, []

        def select(body):
            if body.child == 34 and not body.fresh and body.current == 0 and not observed:
                n, spawner = body.native, body.carrier
                self.assertEqual(spawner.child, 33)
                ptr, = struct.unpack("<I", n.cpu.mem_read(body.actor + 0x2e4, 4))
                self.assertEqual(ptr, spawner.actor)
                cond = body.move["transitions"][0]["condition"]
                self.assertEqual(cond["steps"][0]["tests"],
                                 [[33, True, [145, 39], [0, 0], [36, 1381060928]]])
                observed.append(body.matches(cond))
                # Leave the pointer and all move data intact. Disable
                # the category lookup for one isolated predicate call.
                try:
                    n.put(ptr + 0x2d0, "B", 0)
                    observed.append(body.matches(cond))
                finally:
                    n.put(ptr + 0x2d0, "B", 1)
                observed.append(body.matches(cond))
            return ordinary(body)

        with patch.object(_Body, "select", select):
            self.assertEqual(self.replay(16), [(24, 14850)])
        self.assertEqual(observed, [False, True, False])
        self.assertEqual(self.replay(32, rival="filia", side=2), [(24, 14850)])
        self.assertEqual(self.replay(32, aerial=True), [])

    def test_travelling_hitbox(self):
        for gap, first in ((350, 31), (500, 32), (650, 34), (780, 36)):
            with self.subTest(gap=gap):
                self.assertEqual(self.replay(64, gap=gap)[0], (first, 15250))
        self.assertEqual(self.replay(64, rival="filia", side=2),
                         [(37, 15250), (42, 15000), (47, 14750), (52, 14532), (58, 14341)])

    def test_cache_filter(self):
        case = dict(character="robofortune", player=2)
        for move in range(162, 168):
            self.assertTrue(lasers.affects(case, [dict(move=20, p2_move=move)]))
        self.assertFalse(lasers.affects(case, [dict(move=162, p2_move=20)]))
        self.assertFalse(lasers.affects(dict(case, character="peacock"), [dict(p2_move=162)]))


if __name__ == "__main__":
    LaserTags.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
