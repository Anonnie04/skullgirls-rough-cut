"""Check Cerebella's standing LK against Filia's Gregor in the original image."""

from itertools import product
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from filia_reference import UnsupportedTransition
from roster_reference import RosterReference
from roster_trades import contact, prepare


def inputs(gap, filia, right):
    # The super-trade regression counts the Gregor chord as tick zero.
    # Six neutral frames and the two preceding directions come first.
    back = 1 if right else 2
    facing_right = right if filia == 0 else not right
    frames = []
    command = {-2: 4, -1: 4 | back, 0: back | 384}
    for tick in range(-8, 123):
        gregor = command.get(tick, 0)
        kick = 128 if tick == 113 else 0
        frames.append((gregor, kick) if filia == 0 else (kick, gregor))
    return dict(character="cerebella", opponent="filia", player=2 - filia,
                facing_right=facing_right, x=1875 + (-gap if facing_right else gap) // 2,
                gap=gap, frames=frames, meter=(500, 500))


def horizontal_gaps(scene, source, target):
    attacks = scene.world(source, 0)
    hurts = scene.world(target, 1)
    # 0049e9ed through 0049ea2f accept equal edges on either axis.
    return [max(left - r, l - right)
            for top, bottom, left, right in attacks for t, b, l, r in hurts
            if bottom <= t and b <= top]


class GregorTrade(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        cls.game = RosterReference(args.exe, args.dump, args.data, args.modules)

    def check_impact(self, gap, filia, right, order):
        scene = self.game.collision
        prefix, pair = [], []
        create = scene.participants

        def participants(*args):
            pair.extend(create(*args))
            return pair

        case = inputs(gap, filia, right)
        with patch.object(scene, "participants", participants):
            with self.assertRaisesRegex(UnsupportedTransition, "^tick 130, simultaneous strikes$"):
                prefix.extend(self.game.run_case(case))
        self.assertEqual(len(prefix), 130)
        self.assertFalse(any(row[field] for row in prefix
                             for field in ("hits", "blocked", "p2_hits", "p2_blocked")))
        f, c = pair[filia], pair[1 - filia]
        self.assertEqual((f.current, f.pose, c.current, c.pose), (172, 582, 100, 202))
        self.assertTrue(f.eligible() and c.eligible())
        self.assertEqual(abs(f.x - c.x), gap - 626)
        trade = gap == 750
        spaces = horizontal_gaps(scene, f, c)
        self.assertEqual((min(spaces), sum(v <= 0 for v in spaces)), (-9, 4) if trade else (41, 0))
        self.assertEqual(sum(v <= 0 for v in horizontal_gaps(scene, c, f)), 6 if trade else 5)

        # Keep both live descriptors through the two original 0049e470 calls.
        # Dispatch incoming scripts only once detection is complete.
        scripts = [prepare(scene, p, i) for i, p in enumerate(pair)]
        for source in order:
            if source == filia and not trade:
                with self.assertRaisesRegex(UnsupportedTransition, "original did not accept both strikes"):
                    contact(scene, f, c)
                self.assertEqual(scene.cpu.mem_read(c.actor + 0x366, 1)[0] & 3, 0)
            else:
                contact(scene, pair[source], pair[1 - source])
        for source in order:
            if source == filia and not trade:
                continue
            target = pair[1 - source]
            flags = scene.cpu.mem_read(target.actor + 0x366, 1)[0]
            self.assertEqual(flags & 3, 1)
            address, = struct.unpack("<I", scene.cpu.mem_read(target.actor + 0x380, 4))
            target.incoming = scripts[source][address]
            target.set(6, 1)
            scene.native.put(target.actor + 0x366, "B", flags & ~3)
            scene.source_direction(target)
            target.animate()
            self.assertIsNone(target.incoming)

        sign = 1 if right else -1
        self.assertEqual((f.slot(0x40), c.slot(0x40)), (14900, 15050 if trade else 15500))
        self.assertEqual((f.slot(0x35), c.slot(0x35)), (20, 30 if trade else 0))
        self.assertEqual((f.slot(0x9e) * f.sign, c.slot(0x9e) * c.sign),
                         (-11 * sign, 24 * sign if trade else 0))
        # This is the isolated call-order effect, not a scene-order claim.
        stop = 4 if trade and order[-1] == filia else 7
        self.assertEqual((f.slot(0x34), c.slot(0x34)), (stop, stop))

    def run_gap(self, gap):
        for filia, right, order in product((0, 1), (True, False), ((0, 1), (1, 0))):
            with self.subTest(gap=gap, filia=filia, right=right, order=order):
                self.check_impact(gap, filia, right, order)

    def test_kick_only(self):
        self.run_gap(800)

    def test_both_hit(self):
        self.run_gap(750)


if __name__ == "__main__":
    GregorTrade.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
