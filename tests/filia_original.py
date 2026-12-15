"""Exercise the original-only Filia replay without running filia-trace."""

import argparse
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from filia_reference import FiliaReference, UnsupportedTransition, _Projectile, _Trial


def options(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--dump", type=Path, default=ROOT / "build/filia-parity/skullgirls-foit-dump.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    return parser.parse_known_args(argv)


class OriginalFilia(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        cls.game = FiliaReference(cls.args.exe, cls.args.dump, cls.args.data, cls.args.modules)

    def trace(self, inputs, **kwargs):
        rows = list(self.game.run(inputs, **kwargs))
        self.assertEqual([r["tick"] for r in rows], list(range(len(inputs))))
        return rows

    def expect(self, row, **values):
        self.assertEqual({k: row[k] for k in values}, values, f"tick {row['tick']}")

    def test_stand_jab(self):
        rows = self.trace([16] + [0] * 22)
        self.assertEqual([r["tick"] for r in rows if r["eligible"]], [5, 6, 7])
        self.expect(rows[5], move=97, record=7, pose=200, active=1, damage=300)
        self.expect(rows[8], active=0, damage=0)
        self.expect(rows[22], move=20, record=1, pose=2, ticks_left=3)

    def test_immediate_dispatchers(self):
        class Observed(_Trial):
            def apply_record(self, record):
                path.append((self.current, record))
                super().apply_record(record)

        game = self.game
        game.native.set_floor(64)
        for right in (True, False):
            forward = 2 if right else 1
            for lead, command, marker, visible in (([], 16, 95, 97), ([forward] * 30, 0, 28, 20)):
                path = []
                actor = Observed(game.native, game.tables, game.fighter, right, 1200 if right else 2550, 1300)
                for key in [0] * 4 + lead:
                    actor.advance(key)
                path.clear()
                self.assertEqual(actor.advance(command)["move"], visible)
                self.assertEqual(path, [(marker, 0), (visible, 0), (visible, 1)])

    def test_assist_taunt_input(self):
        game = self.game
        game.native.set_floor(64)
        actor = _Trial(game.native, game.tables, game.fighter, True, 1500, 780)
        # The 28-byte sample starts with three direction bytes. Exhaust
        # all prior/current button masks in the native chord builder.
        slot = -28 + 3 + 13
        for previous in range(64):
            for buttons in range(64):
                actor.last_keys = previous << 4
                actor.sample(buttons << 4)
                self.assertEqual(actor.samples[slot], 4, (previous, buttons))
        link = next(e for e in game.fighter["moves"][458]["transitions"] if e["target"] == 169)
        actor.sample(0)
        self.assertFalse(actor.matches(link["condition"]))
        # A synthetic press verifies the selector only. It does not map
        # an ordinary input to the assist.
        actor.samples[slot] = 0
        game.native.cpu.mem_write(actor.inputs, bytes(actor.samples))
        self.assertTrue(actor.matches(link["condition"]))

    def test_jump_and_touchdown(self):
        rows = self.trace([8] + [0] * 48)
        self.expect(rows[3], move=52, y=0)
        self.expect(rows[4], move=59, y=32, vy=30.5)
        self.expect(rows[47], move=78, y=0, vy=-34)
        self.expect(rows[48], move=41, y=0, vy=0)

    def test_ringlet_and_reset(self):
        neutral = self.trace([0] * 5)
        rows = self.trace([4, 6, 18] + [0] * 58, gap=1300)
        self.assertEqual([r["tick"] for r in rows if r["spikes"]], list(range(20, 60)))
        self.expect(rows[20], move=146, spike_x=1370)
        self.assertEqual(self.trace([0] * 5), neutral)

    def test_tricobezoar_viewport_exit(self):
        game = self.game
        game.native.set_floor(64)
        spawn, = (s for frame in game.fighter["moves"][191]["frames"] for s in frame["spawns"]
                  if s["child"] == 3)
        for right in (True, False):
            with self.subTest(right=right):
                owner = _Trial(game.native, game.tables, game.fighter, right, 1375 if right else 2375, 1000)
                ball = _Projectile(owner, dict(spawn, x=312, y=-37.5))
                for age in range(27):
                    self.assertTrue(ball.tick(), age)
                    if age < 2:
                        self.assertEqual((ball.pose, ball.hit), (1191, None))
                    elif age < 4:
                        self.assertEqual((ball.pose, ball.x, ball.y, ball.hit["damage"]),
                                         (1192, 1875, 125, 4750))
                    else:
                        self.assertEqual(ball.pose, 1193 + (age - 4) // 2 % 8)
                        self.assertEqual(ball.y, 125 + 25 * (age - 3))
                        self.assertEqual(ball.hit["damage"], 3000)
                self.assertEqual(int(ball.x), 2641 if right else 1108)
                self.assertFalse(ball.tick())

    def test_connected_descriptor(self):
        p1 = [0] * 4 + [16] + [0] * 15
        for right in (True, False):
            with self.subTest(right=right):
                rows = self.trace(p1, right=right, gap=95, p2_inputs=[0] * len(p1))
                self.expect(rows[9], active=1, eligible=1, hits=1, p2_life=15200, p2_pose=694, p2_stop=7)
                self.expect(rows[10], active=1, eligible=0, hits=1, p2_stop=6)
                self.expect(rows[16], active=1, eligible=0, hits=1, p2_stop=0)
                self.expect(rows[19], active=0, eligible=0, hits=1)

    def test_super_flash_preserves_stun(self):
        p1 = [0] * 4 + [16] + [0] * 5 + [2, 4, 54] + [0] * 62
        rows = self.trace(p1, gap=95, p2_inputs=[0] * len(p1))
        self.expect(rows[17], move=182, hits=1)
        self.expect(rows[20], p2_x=1621, p2_vx=2)
        self.expect(rows[73], move=182, hits=1, p2_pose=695)
        self.expect(rows[74], hits=2, p2_pose=729, p2_life=14800)

    def test_ringlet_pauses_during_gregor(self):
        p1 = [0] * 4 + [4, 6, 18] + [0] * 19 + [4, 5, 385] + [0] * 146
        rows = self.trace(p1, gap=95, p2_inputs=[0] * len(p1))
        self.expect(rows[24], move=146, spikes=1)
        self.expect(rows[32], move=171, p2_pose=10, spikes=1)
        self.expect(rows[129], hits=0, spikes=1)
        self.expect(rows[130], hits=1, p2_life=14900, p2_stop=28)
        self.expect(rows[132], hits=2, p2_life=14750)
        self.expect(rows[173], spikes=1)
        self.expect(rows[174], spikes=0)

    def test_ground_throw_and_tech(self):
        p1 = [0] * 4 + [144] + [0] * 80
        for right in (True, False):
            with self.subTest(right=right):
                p2 = [0] * len(p1)
                p2[24] = 144
                tech = self.trace(p1, right=right, gap=95, p2_inputs=p2)
                self.expect(tech[25], move=125, hits=1)
                self.expect(tech[-1], move=20, p2_life=15500)
                p2[24:26] = [0, 144]
                late = self.trace(p1, right=right, gap=95, p2_inputs=p2)
                self.expect(late[11], move=123, record=1, hits=1, p2_pose=702)
                self.expect(late[41], hits=2, p2_life=15288)
                self.expect(late[83], hits=5, p2_life=14652, p2_y=75, p2_vx=26 if right else -26, p2_vy=8)

    def test_air_throw_anchor(self):
        p1 = [0] * 4 + [8] * 4 + [0] * 4 + [144] + [0] * 63
        p2 = [0] * 4 + [8] * 4 + [0] * 68
        rows = self.trace(p1, gap=95, p2_inputs=p2)
        self.expect(rows[19], move=133, hits=1, p2_x=1669, p2_y=332, p2_pose=702)
        self.expect(rows[34], hits=1, p2_life=15200)
        self.expect(rows[61], hits=2, p2_life=15200)
        self.expect(rows[75], hits=2, p2_life=14200, p2_vx=15, p2_vy=-25)

    def test_corner_carry(self):
        p1 = [0] * 4 + [144] + [0] * 79
        rows = self.trace(p1, gap=95, x=3480, p2_inputs=[0] * len(p1))
        self.expect(rows[11], x=3472, p2_x=3714)
        self.expect(rows[12], x=3496, p2_x=3738)
        self.expect(rows[29], x=3602.5, p2_x=3738.5)
        self.expect(rows[30], x=3602.5, p2_x=3701.5)
        self.expect(rows[83], x=3587, p2_x=3611.5)

    def test_unsupported_input_stops_before_the_frame(self):
        rows = self.game.run([0, 0, 3, 16])
        self.expect(next(rows), tick=0, move=20)
        self.expect(next(rows), tick=1, move=20)
        with self.assertRaisesRegex(UnsupportedTransition, "tick 2, unsupported practice mask"):
            next(rows)
        with self.assertRaises(StopIteration):
            next(rows)


if __name__ == "__main__":
    OriginalFilia.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
