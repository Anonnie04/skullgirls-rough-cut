"""Bounded native strike emitters, alternate player slots and fail-closed checks."""

from collections import Counter
from copy import deepcopy
import importlib
from pathlib import Path
import struct
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
import roster_spawn_contacts as spawns
import roster_spawn_scene
from roster_fast import FastRosterReference

runner = importlib.import_module("compare-roster")


def case(name, inputs, count, gap=780, side=1, opponent=None):
    masks = inputs + [0] * (count - len(inputs))
    frames = [(0, m) if side == 2 else (m, 0) for m in masks]
    return dict(character=name, opponent=opponent or name, player=side,
                facing_right=side == 1, gap=gap, frames=frames)


class SpawnContacts(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        game = cls.game = FastRosterReference(args.exe, args.dump, args.data, args.modules)
        runner.configure(game)
        runner.extensions.configure(game)
        spawns.configure(game)
        if not any(module is roster_spawn_scene for module, _ in runner.extensions.ADAPTERS):
            roster_spawn_scene.configure(game)

        # Install before the first trial so no translated RNG block can
        # bypass a later diagnostic hook.
        from unicorn import UC_HOOK_CODE
        cls.rows, cls.draws = [], []

        def draw(raw, address, size, data):
            cls.draws.append((len(cls.rows), struct.unpack("<I", raw.mem_read(0xc5efe4, 4))[0]))

        cpu = getattr(game.native.cpu, "cpu", game.native.cpu)
        handle = cpu.hook_add(UC_HOOK_CODE, draw, begin=0x48be70, end=0x48be70)
        cls.addClassCleanup(cpu.hook_del, handle)

    def replay(self, stream):
        self.rows.clear()
        self.draws.clear()
        requests = []
        ordinary = spawns._Emission.enter

        def enter(obj, emission):
            requests.append((len(self.rows), obj.index, emission[0]))
            ordinary(obj, emission)
            self.assertGreaterEqual(len(obj.manager.children), 1)
            for particle in obj.manager.children:
                target, = struct.unpack("<I", particle.native.cpu.mem_read(particle.actor + 0x2e0, 4))
                self.assertEqual(target, obj.target.actor)

        with patch.object(spawns._Emission, "enter", enter):
            self.rows.extend(self.game.run_case(stream))
        self.assertEqual(len(self.rows), len(stream["frames"]))
        manager = next(m for m in self.game.paired_children if m.side == stream["player"] - 1)
        effects = getattr(manager.owner, "flames", None)
        return requests, Counter(effects.created if effects else [])

    def test_tear_shot_and_ignition(self):
        shot = [0] * 4 + [1] * 36 + [18]
        toss = [0] * 4 + [8] * 4 + [0] * 4 + [4, 5, 129] + [128] * 22
        for stream, birth, bursts, life in (
                (case("parasoul", shot, 196), (87, 66, (2184, 287)), 12, 15125),
                (case("parasoul", toss, 192, 400, 2, "filia"), (170, 66, (2163, 271)), 8, 15100)):
            with self.subTest(side=stream["player"]):
                requests, children = self.replay(stream)
                self.assertEqual(requests, [birth])
                self.assertEqual(children, {66: 1, 67: bursts})
                self.assertEqual(len(self.draws), bursts)
                self.assertEqual(self.draws[0], (birth[0], 1))
                victim = "p2_life" if stream["player"] == 1 else "life"
                self.assertEqual(self.rows[birth[0]][victim], life)

    def test_disjoint_tear_preserves_original_path(self):
        stream = case("parasoul", [0] * 4 + [1] * 36 + [34], 196)
        requests, children = self.replay(stream)
        self.assertFalse(requests or children or self.draws)
        self.assertFalse(any(row["hits"] for row in self.rows))

    def test_egret_bullets_use_both_predicates(self):
        stream = case("parasoul", [0] * 4 + [4, 5, 49], 317)
        requests, children = self.replay(stream)
        bullets = Counter(i for m in self.game.spawn_scene for i in m.created)
        self.assertEqual((bullets[49], bullets[50]), (46, 23))
        self.assertEqual(requests, [(62, 66, (2175, 281))])
        self.assertEqual(children, {66: 1, 67: 43})
        self.assertEqual(len(self.draws), 43)

    def test_squigly_flame_and_rng(self):
        stream = case("squigly", [0] * 4 + [68] + [4] * 152, 157, 95)
        requests, children = self.replay(stream)
        self.assertEqual(requests, [(22, 89, (1607, 114))])
        self.assertEqual(children, {89: 1, 90: 25})
        self.assertEqual(len(self.draws), 25)
        self.assertEqual(self.rows[22]["p2_life"], 15200)
        self.assertEqual(self.rows[-1]["hits"], 4)

    def test_annie_shares_rng_with_other_emitters(self):
        stream = case("annie", [0] * 4 + [4, 5, 65], 162)
        requests, children = self.replay(stream)
        self.assertEqual(requests, [(42, 35, (2239, 335))])
        self.assertEqual(children, {35: 1, 36: 21})
        self.assertEqual(len(self.draws), 123)
        self.assertEqual([seed for _, seed in self.draws].count(1), 1)
        self.assertLess(self.draws[0][0], 42)

    def test_sagan_beam_reuses_only_retired_bursts(self):
        stream = case("annie", [0] * 4 + [4, 6, 50], 317)
        requests, children = self.replay(stream)
        self.assertEqual(requests, [(70, 35, (2203, 126))])
        self.assertEqual(children, {35: 1, 36: 50})
        self.assertGreater(children[36], spawns.LIMIT)
        self.assertEqual(len(self.draws), 150)
        self.assertEqual(self.rows[-1]["hits"], 23)

    def test_weight_emits_eight_independent_balls(self):
        keys = [0] * 4 + [128, 512, 32, 0, 32, 8] + [0] * 125 + [4, 5, 33] + [32] * 238
        stream = case("peacock", keys, 631, 490)
        births = []

        def observe(tick, side, children):
            if tick == 412:
                births.extend(c["x"] for c in children if c["child"] == 39)

        with patch.object(self.game.collision, "_roster_projectiles", observe):
            self.replay(stream)
        self.assertEqual(births, [2054, 1892, 2146, 1729, 2053, 1791, 2067, 1844])
        self.assertEqual([t for t, _ in self.draws], [378] + [412] * 8)
        self.assertEqual(self.rows[-1]["hits"], 6)

    def test_descendant_audit(self):
        table = self.game.table("squigly")
        deck = list(table.fighter["children"])
        body = SimpleNamespace(fighter={"children": deck}, boxes=table.boxes)
        self.assertTrue(spawns._audit(body, 89))
        for op in ([1, False, [0, 0], [0, 0], [129, 64]],
                   [1, False, [0, 0], [0, 0], [9, 66]]):
            deck[90] = deepcopy(table.fighter["children"][90])
            deck[90]["moves"][0]["frames"][-1]["script"].append(op)
            self.assertFalse(spawns._audit(body, 89))
        deck[90] = deepcopy(table.fighter["children"][90])
        deck[90]["moves"][0]["frames"][-1]["spawns"].append(dict(child=90))
        self.assertFalse(spawns._audit(body, 89))
        deck[90] = table.fighter["children"][90]
        deck[89] = deepcopy(table.fighter["children"][89])
        deck[89]["moves"][0]["frames"][0]["script"].append([1, False, [1, 99], [0, 0], [1, 58]])
        self.assertFalse(spawns._audit(body, 89))

    def test_prior_stop_scope(self):
        for name, reason in (
                ("squigly", "tick 26, squigly post-contact child 89 in move 125"),
                ("annie", "tick 42, annie post-contact child 35 in move 207"),
                ("parasoul", "tick 87, live tear contact requires child 66"),
                ("peacock", "tick 412, nested item child 39")):
            self.assertTrue(spawns.affects(dict(character=name), [], reason))
            self.assertFalse(spawns.affects(dict(character=name), [], None))
            self.assertFalse(spawns.affects(dict(character="eliza"), [], reason))
            self.assertFalse(spawns.affects(dict(character=name), [], "tick 31, simultaneous strikes"))


if __name__ == "__main__":
    SpawnContacts.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
