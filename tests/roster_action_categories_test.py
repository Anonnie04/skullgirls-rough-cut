"""Original-only Eliza and Cerebella dynamic categories and miss boundaries."""

import importlib
from pathlib import Path
import struct
import sys
import unittest

from filia_original import options

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_reference import UnsupportedTransition
import roster_action_categories as adapter

runner = importlib.import_module("compare-roster")


def case(character, masks, *, opponent=None, gap=780, length=75):
    keys = [0] * 4 + masks
    return dict(character=character, opponent=opponent or character, player=1,
                gap=gap, facing_right=True, frames=[(k, 0) for k in keys + [0] * (length-len(keys))])


class ActionCategories(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        a = cls.args
        runner.init_oracle(a.exe, a.dump, a.data, a.modules, True)
        cls.game = runner.oracle
        adapter.configure(cls.game)

    def test_replay_scope(self):
        for name, moves in adapter._RULES.items():
            for label, *_ in moves.values():
                reason = f"tick 17, character callback in {label}"
                self.assertTrue(adapter.affects(dict(character=name), [], reason))
                self.assertFalse(adapter.affects(dict(character="filia"), [], reason))
        for reason in (None, "tick 19, character callback in Burst_ForReal",
                       "tick 104, capture in s.Sek_SuperLunge"):
            self.assertFalse(adapter.affects(dict(character="eliza"), [], reason))
        reason = "tick 43, Sekhmet blood contact in move 226"
        self.assertTrue(adapter.affects(dict(character="eliza", opponent="filia"), [], reason))
        self.assertFalse(adapter.affects(dict(character="eliza", opponent="eliza"), [], reason))

    def test_registry_by_actor_and_stream(self):
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP

        game, n = self.game, self.game.native
        cpu = n.cpu

        def contains(actor, index, tag):
            n.put(n.stack, "III", n.stop, tag, actor.actor)
            cpu.reg_write(UC_X86_REG_ECX, actor.tables.definitions[index])
            cpu.reg_write(UC_X86_REG_ESP, n.stack)
            n.run(0x69DC70, n.stop)
            return cpu.reg_read(UC_X86_REG_EAX) & 255

        # Use the same worker as the older category adapter in both orders.
        other = case("annie", [16], length=16)
        before = list(game.run_case(other))
        for name, rules in adapter._RULES.items():
            table = game.table(name)
            scene = game.collision
            scene.sides = table, table
            scene.meter = (500, 500)
            for index, (label, tag, dest, ops) in rules.items():
                first, second = scene.participants(game, True, 1500, 780)
                for actor in (first, second):
                    actor.current, actor.move = index, table.moves[index]
                    actor.set(0x27, index)
                    n.put(actor.actor + 0x2EC, "I", table.prepare(index))
                    self.assertEqual(actor.move["name"], label)
                    self.assertEqual(contains(actor, index, tag), 0)
                add = [118, False, [1, 39], [36, tag], [1, dest]]
                first.dispatch([add])
                self.assertEqual(contains(first, index, tag), 1)
                self.assertEqual(contains(second, index, tag), 0)
                first.dispatch([add])
                self.assertEqual(first.slot(dest), 0, "duplicate insertion")
                second.dispatch([add])
                if 119 in ops:
                    first.dispatch([[119, *add[1:]]])
                    self.assertEqual(contains(first, index, tag), 0)
                self.assertEqual(contains(second, index, tag), 1)
                with self.assertRaisesRegex(UnsupportedTransition, "character callback"):
                    first.dispatch([[118, False, [1, 39], [36, tag ^ 1], [1, dest]]])
                new = scene.participants(game, True, 1500, 780)
                self.assertFalse(any(contains(point, index, tag) for point in new))
        self.assertEqual(list(game.run_case(other)), before)

    def test_separated_strikes_and_owner_life(self):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_EAX

        game = self.game
        cpu = getattr(game.native.cpu, "cpu", game.native.cpu)
        for button, move, tick, life, count in ((17, 220, 23, 15298, 3),
                                                 (33, 217, 25, 15244, 4),
                                                 (65, 225, 25, 14994, 3)):
            evidence = []

            def miss(raw, address, size, extra):
                desc, = struct.unpack("<I", raw.mem_read(game.native.entity + 0xA000 + 0x378, 4))
                if not desc:
                    return
                child, = struct.unpack("<h", raw.mem_read(desc + 10, 2))
                if child != 65:
                    return
                node, = struct.unpack("<I", raw.mem_read(desc + 0x28, 4))
                nodes = 0
                while node and nodes <= count:
                    node, = struct.unpack("<I", raw.mem_read(node + 28, 4))
                    nodes += 1
                evidence.append((raw.reg_read(UC_X86_REG_EAX) & 255, nodes))

            hook = cpu.hook_add(UC_HOOK_CODE, miss, begin=0x49EBCD, end=0x49EBCD)
            try:
                rows = list(game.run_case(case("eliza", [4, 5, button])))
            finally:
                cpu.hook_del(hook)
            self.assertEqual((rows[tick]["move"], rows[tick]["life"]), (move, life))
            self.assertEqual(rows[-1]["p2_life"], 15500)
            self.assertTrue(evidence)
            self.assertEqual(set(evidence), {(0, count)})

    def test_axe_blood_request(self):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_EAX
        cpu = getattr(self.game.native.cpu, "cpu", self.game.native.cpu)
        requests = []
        rows = []

        def request(raw, address, size, extra):
            requests.append((len(rows), raw.reg_read(UC_X86_REG_EAX) & 255))

        hook = cpu.hook_add(UC_HOOK_CODE, request, begin=0x4A120A, end=0x4A120A)
        try:
            for row in self.game.run_case(case("eliza", [4, 5, 65], opponent="filia", length=162)):
                rows.append(row)
                if row["tick"] == 43:
                    manager, = self.game.spawn_scene
                    drop, = manager.live
                    self.assertEqual((drop.child, drop.current, drop.x, drop.y), (65, 1, 2197, 41))
                    self.assertEqual((drop.slot(158), drop.slot(159)), (13, 15))
                    self.assertEqual((manager.owner.slot(139), manager.owner.slot(67)), (1, 720))
                elif row["tick"] == 120:
                    drop, = self.game.spawn_scene[0].live
                    self.assertEqual((drop.child, drop.current, drop.y), (65, 3, 0))
        finally:
            cpu.hook_del(hook)
        self.assertEqual(requests, [(43, 1)])
        self.assertEqual((rows[42]["life"], rows[43]["life"], rows[43]["p2_life"]), (14958, 14300, 14500))
        self.assertEqual((rows[43]["stop"], rows[43]["p2_stop"]), (13, 14))
        self.assertEqual((rows[161]["life"], rows[161]["p2_life"]), (14036, 14500))

    def test_unverified_overlap_stops_before_blood(self):
        rows = []
        with self.assertRaisesRegex(UnsupportedTransition, "Sekhmet blood contact in move 226"):
            rows.extend(self.game.run_case(case("eliza", [4, 5, 65], gap=700)))
        self.assertEqual(len(rows), 43)
        self.assertEqual(rows[-1]["p2_life"], 15500)

    def test_other_callbacks_complete(self):
        for name, masks, old_stop, move in (("eliza", [4, 5, 257], 11, 178),
                                              ("cerebella", [2, 4, 70], 51, 185)):
            rows = list(self.game.run_case(case(name, masks, length=100)))
            self.assertEqual(len(rows), 100)
            self.assertEqual(rows[old_stop]["move"], move)


if __name__ == "__main__":
    ActionCategories.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
