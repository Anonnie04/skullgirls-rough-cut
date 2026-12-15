"""Exercise the installed object clocks independently of the Windows simulation."""
import importlib
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from filia_reference import UnsupportedTransition
from roster_fast import FastRosterReference
from roster_reference import RosterReference
from roster_scenarios import generate_scenarios
import roster_spawn_scene as scene

runner = importlib.import_module("compare-roster")


class ObjectReplay(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def start(cls, backend):
        args = cls.args
        game = backend(args.exe, args.dump, args.data, args.modules)
        runner.configure(game)
        runner.extensions.configure(game)
        runner.spawns.configure(game)
        return game

    @classmethod
    def setUpClass(cls):
        cls.game = cls.start(FastRosterReference)

    def case(self, name, suffix, side=1):
        table = self.game.table(name)
        rows = generate_scenarios(table.fighter, opponents=("filia",), players=(side,))
        return next(row for row in rows if row["id"].endswith("." + suffix))

    def test_marie_nested_carriers_and_shared_command_ring(self):
        sample = self.case("marie", "j-mp-to-j-hp.cancel.r")
        nested = set()
        rows = []
        for row in self.game.run_case(sample):
            rows.append(row)
            manager, = self.game.spawn_scene
            if not manager.live:
                continue
            self.assertEqual(len(manager.live), len({actor.actor for actor in manager.live}))
            for body in manager.live:
                self.assertEqual(scene._read(body, 0x2d4), manager.owner.actor)
                self.assertEqual(scene._read(body, 0x2e4), body.carrier.actor)
                self.assertEqual(body.history, manager.owner.history)
                if body.carrier is not manager.owner:
                    nested.add((body.carrier.child, body.child))
        self.assertEqual(len(rows), len(sample["frames"]))
        self.assertIn((30, 27), nested)
        self.assertEqual(len(manager.created), 24)
        self.assertEqual(rows[-1]["hits"], 3)

    def test_seed_from_reset_in_both_backends(self):
        sample = self.case("blackdahlia", "s-reload-lp.special.l", 2)
        sample["frames"] = sample["frames"][:45]

        def observed(game, case):
            rows = list(game.run_case(case))
            manager, = game.spawn_scene
            self.assertEqual(manager.side, 1)
            self.assertIn(36, manager.created)
            self.assertEqual(len(rows), 45)
            return rows, manager.created, manager.updates, bytes(game.native.cpu.mem_read(0xc5efe4, 4))

        before = observed(self.game, sample)
        # A result label must never influence the way an input stream runs.
        self.assertEqual(before, observed(self.game, dict(sample, expected_move=0)))
        self.assertEqual(before, observed(self.start(RosterReference), sample))

    def test_robot_beam_emits_on_every_accepted_hit(self):
        sample = self.case("robofortune", "s-superlaser.super.r")
        rows = list(self.game.run_case(sample))
        manager, = self.game.spawn_scene
        self.assertEqual(len(rows), len(sample["frames"]))
        self.assertEqual(manager.created, [53] + [30]*30)
        self.assertEqual(manager.hits, 30)
        self.assertEqual([b["tick"] for a, b in zip(rows, rows[1:]) if a["hits"] != b["hits"]][:4],
                         [143, 147, 151, 155])
        self.assertFalse(manager.live)

    def test_release_replays_from_reset_and_rejects_close_contact(self):
        case = self.case("marie", "s-giganpunch-h.release.r")
        rows = list(self.game.run_case(case))
        self.assertEqual(len(rows), 252)
        self.assertEqual([r["tick"] for r in rows], list(range(252)))
        self.assertIn(178, {r["move"] for r in rows})
        manager, = self.game.spawn_scene
        self.assertEqual(manager.created[0], 35)
        for gap in (95, 120):
            with self.assertRaisesRegex(UnsupportedTransition, "Marie s.HK conditional contact"):
                list(self.game.run_case(dict(case, gap=gap)))

    def test_jazz_combo_retains_slots_after_despawn(self):
        sample = self.case("bigband", "s-jazzcombo.super.r")
        rows = list(self.game.run_case(sample))
        manager, = self.game.spawn_scene
        self.assertEqual(len(rows), len(sample["frames"]))
        self.assertEqual(len(manager.created), 201)
        self.assertEqual(set(manager.created), {54, 55, 56, 57, 58})
        self.assertFalse(manager.live)
        self.assertEqual(rows[-1]["hits"], 56)
        self.assertTrue(all(0 <= b["hits"]-a["hits"] <= 1 for a, b in zip(rows, rows[1:])))

    def test_allocation_limit_is_a_stop(self):
        sample = self.case("beowulf", "j-d-hk.whiff.r")
        list(self.game.run_case(sample))
        manager, = self.game.spawn_scene
        self.assertEqual(manager.created, [1])
        manager.created *= scene.LIMIT
        with self.assertRaisesRegex(UnsupportedTransition, "actor capacity"):
            manager.spawn(manager.owner, {"child": 1})


if __name__ == "__main__":
    ObjectReplay.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
