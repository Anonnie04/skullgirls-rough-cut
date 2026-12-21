"""Probe Marie's real reserve projectile and the isolated overlap controls."""

from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from filia_reference import UnsupportedTransition
from roster_fast import FastRosterReference
from roster_reserve import FIELDS
import roster_reserve_children as children
import roster_reserve_punch as punch
from roster_visuals import _disjoint


class HeavyPunch(unittest.TestCase):
    args, _ = options([])

    def test_live_point_and_isolated_controls(self):
        a = self.args
        game = FastRosterReference(a.exe, a.dump, a.data, a.modules)
        game.native.set_floor(64)
        for player in (1, 2):
            for right in (True, False):
                with self.subTest(player=player, right=right):
                    self.visit(game, dict(character="marie", player=player, right=right,
                                          opponent="marie", target=177, ordinal=24, probe="named",
                                          behind=0, gap=1300, defense=-1, intent="action"))

    def visit(self, game, case):
        isolated, far, live = ({"frames": []} for _ in range(3))
        with self.assertRaisesRegex(UnsupportedTransition, "child 35 overlaps isolated dummy"):
            children.measure(game, case, isolated)
        self.assertEqual(len(isolated["frames"]), 115)
        children.measure(game, dict(case, gap=2000), far)
        self.assertEqual(len(far["frames"]), 134)
        self.assertGreater(far["checked_attacks"], 0)
        self.assertEqual(far["departure"], "NotPoint_ExitScreen_Taunt")

        scene = game.collision
        ordinary = scene.native_contact
        calls = []

        def contact(source, victim):
            # Check the live defender's record and the original assigned
            # recoil owner before the separate impulse stage can bind it.
            marker = struct.unpack("<ii", game.native.cpu.mem_read(victim.actor + 0x3a4, 8))
            # In slot one Marie reaches this idle pose on tick 114,
            # two ticks later than the slot-two neutral actor.
            left = 7 if case["player"] == 2 else 5
            self.assertEqual((victim.pose, marker), (6, (17, left)))
            self.assertFalse(_disjoint(scene, source, victim))
            hit = ordinary(source, victim)
            self.assertIs(hit, False)  # native_contact returns the block flag
            owner, = struct.unpack("<I", game.native.cpu.mem_read(victim.actor + 0x37c, 4))
            self.assertEqual(owner, source.parent.actor)
            self.assertNotEqual(owner, source.actor)
            calls.append((len(live["frames"]), source.child, source.current, source.pose))
            return hit

        with patch.object(scene, "native_contact", contact):
            punch.measure(game, case, live)
        self.assertNotIn("unreached", live)
        self.assertEqual(calls, [(115, 35, 5, 1529)])
        frames = live["frames"]
        self.assertEqual([{k: f[k] for k in FIELDS["named"]} for f in frames[:115]], isolated["frames"])
        self.assertEqual(live["dispatch"], [483, 483, 177, 178, 178])
        self.assertEqual(live["moves"], [[0, 178], [13, 179], [129, 180]])
        self.assertEqual(live["created"], [35, 35, 32])
        self.assertEqual(live["impacts"], [dict(tick=115, move=5, pose=1529, damage=1000,
                                               child_stop=11, victim_stop=16, life=14500,
                                               victim_move=322, victim_pose=671)])
        self.assertEqual(frames[11]["punch_y"], 14.400001525878906)
        self.assertEqual(frames[115]["punch_y"], 47.14112091064453)
        self.assertEqual(frames[115]["punch_x"], 2396.3427734375 if case["right"] else 1353.6572265625)
        self.assertEqual([f["signal"] for f in frames[127:130]], [1, 0, 0])
        for i, row in enumerate(frames):
            self.assertEqual(row["hits"], int(i >= 115))
            self.assertEqual(row["blocks"], 0)
            self.assertEqual(row["p2_life"], 14500 if i >= 115 else 15500)
            self.assertEqual(row["punch_stop"], 126-i if 115 <= i < 126 else 0)
            self.assertEqual(row["p2_stop"], 131-i if 115 <= i < 131 else 0)
        self.assertEqual(live["recoil"][2], [134, -4, 1498] if case["right"] else [134, 4, 2251])
        self.assertEqual((len(frames), live["exit_tick"], live["departure"]),
                         (145, 145, "NotPoint_ExitScreen_Taunt"))
        self.assertEqual(live["removed"], [[33, 32, 1], [248, 35, 18], [304, 35, 18]])


if __name__ == "__main__":
    HeavyPunch.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
