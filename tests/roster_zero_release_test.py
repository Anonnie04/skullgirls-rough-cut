"""Observe Big Band's native zero-selector release and the full original air throws."""

import importlib
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from roster_inventory import load_table
from roster_scenarios import generate_scenarios
import roster_zero_release as release


runner = importlib.import_module("compare-roster")
# W37 ended before the first zero selector. The full traces were measured
# separately with the counted original routine in all eight arrangements.
PREFIX = "c412a708bf8394622734f19f42db595e71058ad41b7600f7183c4d81b0baff87"
COMPLETE = "67d842aa20a720df045e73a22585434cb1ee6f0a35e9ec83df28a90182819118"


class ZeroRelease(unittest.TestCase):
    args, _ = options([])

    def test_native_release(self):
        args = self.args
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        oracle = runner.oracle
        release.configure(oracle)
        capture = oracle.collision.capture
        release.configure(oracle)
        self.assertIs(capture, oracle.collision.capture)
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_ECX

        cpu = oracle.collision.cpu.cpu
        unlink = release._unlink
        releases = []

        def observe(link):
            owner, victim = link.owner, link.target
            self.assertEqual(owner.slot(0x6F), 0)
            self.assertEqual(owner.current, 154)
            order = []

            def record(raw, address, size, user):
                order.append((address, raw.reg_read(UC_X86_REG_ECX)))

            # Include the nonzero selector's attachment call in the watch
            # list so a release that also repositions the victim fails.
            addresses = (0x49BB87, 0x49BBBF, 0x49BBED, 0x497850, 0x49C7B0)
            cpu.ctl_flush_tb()
            hooks = [cpu.hook_add(UC_HOOK_CODE, record, begin=pc, end=pc) for pc in addresses]
            try:
                unlink(link)
            finally:
                for hook in hooks:
                    cpu.hook_del(hook)
                cpu.ctl_flush_tb()
            self.assertEqual(order, [(0x49BB87, victim.actor), (0x49BBED, victim.actor),
                                     (0x497850, victim.actor), (0x49C7B0, victim.actor),
                                     (0x49C7B0, owner.actor)])
            self.assertIsNone(owner.holding)
            releases.append(order)

        prefixes, complete = {}, {}
        table = load_table("bigband", args.dump, args.data)
        with patch.object(release, "_unlink", observe):
            for case in generate_scenarios(table):
                key = case["id"]
                if ".air-grab.throw." not in key:
                    continue
                with self.subTest(case=key):
                    releases.clear()
                    rows = list(oracle.run_case(case))
                    self.assertTrue(release.affects(case, rows))
                    self.assertEqual(len(rows), 177)
                    self.assertEqual(len(releases), 1)
                    owner, target = ("", "p2_") if case["player"] == 1 else ("p2_", "")
                    self.assertEqual([r[owner + "holding"] for r in rows[127:130]], [1, 0, 0])
                    self.assertEqual([r[owner + "move"] for r in rows[127:130]], [153, 154, 154])
                    self.assertEqual(rows[128][owner + "hits"], 3)
                    self.assertEqual(rows[128][target + "life"], 14150)
                    for field in ("move", "record", "pose", "x", "y", "vx", "vy"):
                        self.assertEqual(rows[127][target + field], rows[128][target + field])
                    self.assertEqual(rows[128][target + "record"], 3)
                    self.assertEqual(rows[129][target + "move"], 326 if case["opponent"] == "bigband" else 278)
                    self.assertLess(rows[129][target + "vy"], 0)
                    self.assertIsNone(runner.outcome(case, rows))
                    prefixes[key], complete[key] = runner.key(rows[:128]), runner.key(rows)
        self.assertEqual(len(complete), 8)
        self.assertEqual(runner.key(sorted(prefixes.items())), PREFIX)
        self.assertEqual(runner.key(sorted(complete.items())), COMPLETE)

    def test_scope(self):
        case = dict(character="bigband", category="contact")
        self.assertTrue(release.affects(case, [dict(p2_holding=1)]))
        self.assertTrue(release.affects(case, [dict(holding=1)]))
        self.assertFalse(release.affects(case, [dict(move=21)]))
        self.assertTrue(release.affects(dict(case, category="throw"), [dict(move=21)]))
        self.assertFalse(release.affects(dict(case, character="filia"), [dict(holding=1)]))


if __name__ == "__main__":
    ZeroRelease.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
