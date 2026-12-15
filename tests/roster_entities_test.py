"""Native paired children and state reuse across input streams."""
from copy import deepcopy
import importlib
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from filia_reference import UnsupportedTransition
from roster_fast import FastRosterReference
from roster_reference import RosterReference
from roster_scenarios import generate_scenarios
import roster_entities as entities

runner = importlib.import_module("compare-roster")


class PairedChildren(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        cls.settings = args.exe, args.dump, args.data, args.modules
        cls.game = FastRosterReference(*cls.settings)
        runner.configure(cls.game)
        runner.extensions.configure(cls.game)

    def case(self, name, suffix, side=1):
        table = self.game.table(name)
        cases = generate_scenarios(table.fighter, opponents=("filia",), players=(side,))
        return next(c for c in cases if c["id"].endswith("." + suffix))

    def test_nested_child_keeps_both_absolute_slots(self):
        for side, facing in ((1, "r"), (2, "l")):
            case = self.case("squigly", "c-lp.whiff." + facing, side)
            rows = list(self.game.run_case(case))
            self.assertEqual(len(rows), len(case["frames"]))
            manager, = self.game.paired_children
            self.assertEqual(manager.side, side-1)
            self.assertEqual(manager.created, [25, 26])
            self.assertGreater(manager.updates, 2)
            self.assertFalse(manager.children)
            self.assertEqual(rows[-1]["hits"] + rows[-1]["p2_hits"], 0)

    def test_reuse_and_counted_original_agree(self):
        case = self.case("marie", "c-mp.whiff.r")

        def trace(game):
            rows = list(game.run_case(case))
            manager, = game.paired_children
            self.assertGreater(len(manager.created), 1)
            self.assertEqual(set(manager.created), {12})
            self.assertGreater(manager.updates, len(rows))
            return rows, manager.updates, bytes(game.native.cpu.mem_read(0xc5efe4, 4))

        first = trace(self.game)
        list(self.game.run_case(self.case("peacock", "c-hp.whiff.l", 2)))
        self.assertEqual(first, trace(self.game))
        counted = RosterReference(*self.settings)
        runner.configure(counted)
        runner.extensions.configure(counted)
        self.assertEqual(first, trace(counted))

    def test_graph_checks_descendants(self):
        source = self.game.table("squigly")
        deck = list(source.fighter["children"])
        deck[26] = deepcopy(deck[26])
        table = SimpleNamespace(fighter={"children": deck}, boxes=source.boxes)
        self.assertTrue(entities._audit(table, 25))
        frame = deck[26]["moves"][-1]["frames"][-1]
        frame["hit"] = {"damage": 0}
        self.assertFalse(entities._audit(table, 25))
        frame["hit"] = None
        frame["script"].append([1, False, [0, 0], [0, 0], [17, 1]])
        self.assertFalse(entities._audit(table, 25))

    def test_interactive_and_unknown_paths_stop(self):
        for name, i in (("fukua", 2), ("annie", 17), ("peacock", 5), ("squigly", -1)):
            self.assertFalse(entities._audit(self.game.table(name), i))
        manager = entities._Manager(None, 0, {}, set())
        manager.created = [0] * entities.LIMIT
        with self.assertRaisesRegex(UnsupportedTransition, "allocation bound"):
            manager.spawn(None, {})

    def test_initializer_is_live_on_owner(self):
        case = self.case("valentine", "s-syringeload-a.special.r")
        prior = None
        for row in self.game.run_case(case):
            manager, = self.game.paired_children
            value = manager.owner.slot(0x63)
            if manager.created:
                self.assertEqual(manager.created, [33])
                self.assertIsNotNone(prior)
                self.assertNotEqual(value, prior)
                break
            prior = value
        else:
            self.fail("Syringe Load never emitted a child")


if __name__ == "__main__":
    PairedChildren.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
