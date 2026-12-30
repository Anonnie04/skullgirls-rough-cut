"""Native per-recipient arbitration, independently checked with a counted CPU."""

from collections import Counter
import importlib
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from peacock_projectiles import Probe
from peacock_supers import SuperReference
from roster_fast import FastRosterReference
from roster_reference import RosterReference
import roster_spawn_contacts
import roster_spawn_scene

runner = importlib.import_module("compare-roster")


def scenario(character, side=1, ticks=317):
    motion = [4, 5, 49] if character == "parasoul" else [4, 6, 50]
    masks = [0] * 4 + motion + [0] * (ticks - 7)
    return dict(character=character, opponent=character if side == 1 else "filia",
                player=side, facing_right=side == 1, gap=780,
                frames=[(m, 0) if side == 1 else (0, m) for m in masks])


class MultiContact(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def worker(cls, kind):
        args = cls.args
        game = kind(args.exe, args.dump, args.data, args.modules)
        runner.configure(game)
        runner.extensions.configure(game)
        roster_spawn_contacts.configure(game)
        if not any(adapter is roster_spawn_scene for adapter, _ in runner.extensions.ADAPTERS):
            roster_spawn_scene.configure(game)
        return game

    @classmethod
    def setUpClass(cls):
        cls.fast = cls.worker(FastRosterReference)

    def observe(self, game, probe):
        rows, contacts = [], []
        ordinary = game.collision.native_contact

        def native(source, target):
            before = int(target.slot(0x34)), int(target.slot(0x40))
            result = ordinary(source, target)
            if result is not None:
                self.assertIs(result, False)
                after = int(target.slot(0x34)), int(target.slot(0x40))
                contacts.append((len(rows), source.child, *before, *after))
            return result

        with patch.object(game.collision, "native_contact", native):
            rows.extend(game.run_case(probe))
        self.assertEqual(len(rows), len(probe["frames"]))
        self.assertTrue(contacts)
        self.assertEqual(max(Counter(c[0] for c in contacts).values()), 1)
        attacker = "" if probe["player"] == 1 else "p2_"
        victim = "p2_" if probe["player"] == 1 else ""
        previous = 0
        for row in rows:
            current = row[attacker + "hits"]
            self.assertIn(current - previous, (0, 1))
            previous = current
        self.assertEqual(previous, len(contacts))
        for tick, _, _, _, stop, life in contacts:
            self.assertEqual((rows[tick][victim + "stop"], rows[tick][victim + "life"]), (stop, life))
        return rows, contacts

    def test_crimson_hunting_volley(self):
        rows, impacts = self.observe(self.fast, scenario("parasoul"))
        self.assertEqual(impacts[:5], [
            (62, 49, 0, 15500, 7, 15380),
            (64, 49, 5, 15380, 7, 15260),
            (67, 49, 4, 15260, 7, 15140),
            (71, 49, 3, 15140, 7, 15035),
            (72, 49, 6, 15035, 7, 14944),
        ])
        self.assertEqual((rows[71]["hits"], rows[72]["hits"]), (4, 5))
        self.assertEqual((rows[-1]["hits"], rows[-1]["p2_life"]), (60, 13394))
        other, _ = self.observe(self.fast, scenario("parasoul", 2))
        self.assertEqual((other[-1]["p2_hits"], other[-1]["life"]), (58, 13442))

    def test_beam_can_hit_during_victim_stop(self):
        for side in (1, 2):
            with self.subTest(side=side):
                _, impacts = self.observe(self.fast, scenario("annie", side))
                self.assertEqual(impacts[:2], [
                    (70, 22, 0, 15500, 12, 15250),
                    (73, 22, 9, 15250, 12, 15000),
                ])
                self.assertEqual(len(impacts), 23)
                self.assertEqual(impacts[-1][-1], 12958)

    def test_close_argus_barrage(self):
        # The standalone super fixture has its own source loop. At gap 300
        # two small lasers overlap Filia at tick 170. The older one wins,
        # and the other can hit one tick later despite the victim's stop.
        args = self.args
        game = SuperReference(args.exe, args.dump, args.data, args.modules)
        for side in (0, 1):
            for right in (0, 1):
                with self.subTest(side=side, right=right):
                    forward = 2 if right else 1
                    masks = [0] * 6 + [4, 4 | forward, 48 | forward] + [0] * 164
                    frames = [(0, k) if side else (k, 0) for k in masks]
                    case = Probe("argus", side, right, "filia", 300, 201, 49, frames)
                    rows = list(game.trial(case))
                    self.assertEqual(len(rows), len(frames))
                    self.assertEqual([(p["hits"], p["stop"]) for p, _ in rows[169:173]],
                                     [(6, 0), (7, 2), (8, 2), (8, 1)])
                    lasers = [e for e in rows[170][1] if e["child"] == 51]
                    self.assertEqual([e["resolved"] for e in lasers[:2]], [1, 0])

    def test_projectile_protection_defers_second_beam_hit(self):
        # 0049ECE1 reads protection bit 0x20 and then the source's 0x90.
        # Change just this contact attempt and restore the native mask.
        scene = self.fast.collision
        ordinary = scene.native_contact
        rows, attempts = [], []

        def protect(source, target):
            if len(rows) != 73:
                return ordinary(source, target)
            mask = int(target.slot(0x3d))
            target.set(0x3d, 0x20)
            try:
                result = ordinary(source, target)
                attempts.append((source.child, source.slot(0x90), mask, result))
                return result
            finally:
                target.set(0x3d, mask)

        with patch.object(scene, "native_contact", protect):
            rows.extend(self.fast.run_case(scenario("annie", ticks=76)))
        self.assertEqual(attempts, [(22, 1, 4, None)])
        self.assertEqual([(r["hits"], r["p2_stop"], r["p2_life"]) for r in rows[73:75]],
                         [(1, 9, 15250), (2, 12, 15000)])

    def test_counted_worker_and_native_branch(self):
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_EIP

        game = self.worker(RosterReference)
        for name in ("parasoul", "annie"):
            with self.subTest(character=name):
                probe = scenario(name, ticks=76)
                self.assertEqual(self.observe(self.fast, probe), self.observe(game, probe))
        # Execute the actual test AL + conditional jump after each call
        # to FUN_005899f0. A true result exits the source scan in both modes.
        cpu = game.native.cpu
        for start, miss, accepted in ((0x58e29a, 0x58e29e, 0x58e2bb),
                                       (0x58e3bf, 0x58e3c3, 0x58e3da)):
            for al, expected in ((0, miss), (1, accepted)):
                cpu.reg_write(UC_X86_REG_EAX, al)
                cpu.emu_start(start, game.native.stop, count=2)
                self.assertEqual(cpu.reg_read(UC_X86_REG_EIP), expected)


if __name__ == "__main__":
    MultiContact.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
