"""Exercise the original Operation handoffs in both point assignments."""

import importlib
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from roster_inventory import load_table
import roster_operation as operation
from roster_scenarios import generate_scenarios
from roster_spawn_scene import _read


runner = importlib.import_module("compare-roster")
PREFIX = "85d916dda442a0adc4f8dcfca08a23f2980e9f5d662402cd2259f0a6a62d5117"
FULL = "9d4d13e46ab68feabb2e93e416da4eb77b48c4dc97fd8483b4d58d6b0fef09b3"


class Operation(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        table = load_table("valentine", args.dump, args.data)
        cls.cases = {c["id"]: c for c in generate_scenarios(table) if ".s-operation" in c["id"]}
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        cls.oracle = runner.oracle
        operation.configure(cls.oracle)

    def test_original_geometry(self):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX

        cpu = self.oracle.collision.cpu.cpu
        original = operation._Carrier.contact
        observed = []

        def contact(link, run):
            helper, target = link.owner, link.target
            self.assertEqual(helper.child, 24)
            self.assertEqual(helper.pose, 1323)
            self.assertEqual(_read(target, 0x334), helper.actor)
            self.assertEqual(len(link.scene.geometry(helper)[1]), 9)
            self.assertFalse(link.scene.geometry(target)[1])

            def watch(raw, address, size, data):
                register = UC_X86_REG_EAX if address == 0x49E5EC else UC_X86_REG_ECX
                observed.append((address, raw.reg_read(register)))

            cpu.ctl_flush_tb()
            hooks = [cpu.hook_add(UC_HOOK_CODE, watch, begin=pc, end=pc) for pc in (0x49E5EC, 0x4A0F05)]
            try:
                result = original(link, run)
            finally:
                for hook in hooks:
                    cpu.hook_del(hook)
                cpu.ctl_flush_tb()
            self.assertEqual(observed, [(0x49E5EC, helper.actor), (0x4A0F05, target.actor)])
            self.assertEqual(result, "capture")
            self.assertEqual(_read(helper, 0x338), 0)
            self.assertEqual(_read(target, 0x334), helper.parent.actor)
            self.assertEqual(_read(helper.parent, 0x338), target.actor)
            return result

        case = self.cases["valentine.vs-filia.p1.s-operation.super.r"]
        with patch.object(operation._Carrier, "contact", contact):
            rows = list(self.oracle.run_case(case))
        self.assertEqual(len(observed), 2)
        self.assertEqual(rows[65]["p2_x"], 2091.500244140625)
        self.assertEqual(rows[66]["p2_x"], 1941.500244140625)
        self.assertEqual(rows[119]["x"], 2021.500244140625)
        self.assertEqual((rows[119]["y"], rows[119]["p2_y"]), (845.5, 845))

    def test_complete_survey(self):
        before = self.oracle.collision.capture
        operation.configure(self.oracle)
        self.assertIs(before, self.oracle.collision.capture)
        prefixes, complete = {}, {}
        for ident, case in self.cases.items():
            with self.subTest(case=ident):
                frames = list(self.oracle.run_case(case))
                self.assertEqual(len(frames), 317)
                owner, victim = ("", "p2_") if case["player"] == 1 else ("p2_", "")
                indices = (60, 66, 95, 119, 145, 214, 226, 280, 316)
                self.assertEqual([frames[t][owner + "move"] for t in indices],
                                 [239, 239, 240, 241, 242, 243, 244, 245, 245])
                self.assertEqual([frames[t][owner + "holding"] for t in indices],
                                 [1, 0, 0, 1, 1, 1, 1, 1, 1])
                self.assertEqual([frames[t][owner + "hits"] for t in indices],
                                 [1, 1, 1, 2, 2, 2, 2, 3, 3])
                self.assertEqual([f[owner + "stop"] for f in frames[119:145]], list(range(25, -1, -1)))
                self.assertEqual(frames[279][victim + "life"], 15500)
                self.assertEqual(frames[280][victim + "life"], 14500)
                self.assertEqual(frames[-1][victim + "life"], 14500)
                self.assertTrue(all(f[owner + "pose"] == 1 for f in frames[280:]))
                failure = "accepted below the meter threshold" if case["intent"] == "reject" else None
                self.assertEqual(runner.outcome(case, frames), failure)
                prefixes[ident], complete[ident] = runner.key(frames[:60]), runner.key(frames)
        self.assertEqual(len(complete), 24)
        self.assertEqual(runner.key(sorted(prefixes.items())), PREFIX)
        self.assertEqual(runner.key(sorted(complete.items())), FULL)

    def test_scope(self):
        reason = "tick 60, capture in Operation_GrabAttempt"
        case = dict(character="valentine")
        self.assertTrue(operation.affects(case, [], reason))
        self.assertFalse(operation.affects(dict(character="filia"), [], reason))
        self.assertFalse(operation.affects(case, [], "tick 60, capture in Operation_TeleportGrab"))
        self.assertFalse(operation.affects(case, [], None))


if __name__ == "__main__":
    Operation.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
