"""Exercise the original s.MP reaction writes without using any host results."""
from copy import copy
import importlib
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from roster_inventory import load_table
from roster_scenarios import generate_scenarios
import roster_life_settlement as life


runner = importlib.import_module("compare-roster")
# Counted original replay starting at 0049B38A, including the mode checks
# before settlement. The digest covers the complete 40 traces and their IDs.
PROOF = "332bcf65cf79de4ce1e35dbe588cc3ff9abaec1d52d0bb66e745f5d971d9e841"
FAMILIES = {"s-mp.close", "s-mp.block", "s-mp.whiff", "s-lp-to-s-mp.cancel", "s-rekkabranch-slow.release"}


class LifeSettlement(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        cls.cases = [c for c in generate_scenarios(load_table("msfortune", args.dump, args.data))
                     if ".".join(c["id"].split(".")[3:-1]) in FAMILIES]
        adapters = tuple(m for m in runner.SCENE_FIXES if m is not life)
        with patch.object(runner, "SCENE_FIXES", adapters):
            runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        cls.game = runner.oracle
        cls.unmodified = staticmethod(cls.game.collision.native_contact)
        life.configure(cls.game)

    def test_original_order(self):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_FPCW
        scene = self.game.collision
        raw = scene.cpu.cpu
        order = (0x49B38A, 0x49B579, 0x49B5D4, 0x49B61A, 0x4984B0)
        calls = []

        def independent(source, target):
            native = target.native
            local = copy(native)

            def run(start, end):
                if start != 0x4984B0 or target.incoming is not None or target.move["name"] != "s.Hit":
                    return native.run(start, end)
                observed = []

                def record(cpu, pc, size, data):
                    observed.append((pc, target.slot(0x40), target.slot(0x41), target.slot(0x3A)))

                raw.reg_write(UC_X86_REG_ESI, target.actor)
                raw.reg_write(UC_X86_REG_EBP, native.stack)
                raw.reg_write(UC_X86_REG_ESP, native.stack - 0x800)
                raw.reg_write(UC_X86_REG_FPCW, 0x37F)
                raw.ctl_flush_tb()
                hooks = [raw.hook_add(UC_HOOK_CODE, record, begin=pc, end=pc) for pc in order]
                try:
                    native.run(0x49B38A, 0x49B650)
                finally:
                    for hook in hooks:
                        raw.hook_del(hook)
                    raw.ctl_flush_tb()
                self.assertEqual(tuple(row[0] for row in observed), order)
                calls.append(observed)

            local.run = run
            with patch.object(target, "native", local):
                return self.unmodified(source, target)

        case = next(c for c in self.cases if c["id"] == "msfortune.vs-filia.p1.s-mp.close.r")
        with patch.object(scene, "native_contact", independent):
            direct = list(self.game.run_case(case))
        self.assertEqual(len(calls), 5)
        self.assertEqual(calls[0][2][1:], (15396.5, 15431, 1))
        self.assertEqual(calls[0][3][1:], (15396, 15431, 1))
        self.assertEqual(calls[-1][3][1:3], (14822, 15049))
        self.assertEqual(direct, list(self.game.run_case(case)))

    def test_complete_originals(self):
        scene = self.game.collision
        current = scene.native_contact
        life.configure(self.game)
        self.assertIs(scene.native_contact, current)
        checked = {}
        for case in self.cases:
            rows = list(self.game.run_case(case))
            self.assertTrue(life.affects(case, rows), case["id"])
            self.assertEqual(len(rows), len(case["frames"]))
            self.assertIsNone(runner.outcome(case, rows))
            checked[case["id"]] = runner.key(rows)
        self.assertEqual(len(checked), 40)
        self.assertEqual(runner.key(sorted(checked.items())), PROOF)

    def test_scope(self):
        second = dict(character="msfortune", opponent="filia", player=2)
        self.assertTrue(life.affects(second, [dict(p2_move=112)]))
        self.assertTrue(life.affects(dict(second, source_move=112), [dict(p2_move=21)]))
        self.assertFalse(life.affects(second, [dict(move=112, p2_move=21)]))
        self.assertTrue(life.affects(dict(second, opponent="msfortune"), [dict(move=112, p2_move=21)]))
        self.assertFalse(life.affects(dict(second, character="painwheel"), [dict(p2_move=112)]))


if __name__ == "__main__":
    LifeSettlement.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
