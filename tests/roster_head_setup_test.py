"""Offline x86 checks for the persistent head, without running a host executable."""

import importlib
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
import roster_head_setup as setup
from roster_inventory import load_table
from roster_scenarios import generate_scenarios

runner = importlib.import_module("compare-roster")
# Original W38 point traces before their first observable head effect.
PREFIX = "f4bbe783feaa239ed2be0499412f33a108bf723b436bca258f482c206f4cb0d7"
FULL = "20a3bea0f02a6feb4be2f2db4a1d3d9176ffe96d73f4e637de025b819c12172f"


def original_record(owner, script):
    """Run the held record's native caller, including 0049B181."""
    from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_EDI, UC_X86_REG_ESI, UC_X86_REG_ESP
    native = owner.native
    for i, (op, test, left, right, dest) in enumerate(script):
        following = owner.code + 36 * (i + 1) if i + 1 < len(script) else 0
        native.put(owner.code + 36 * i, "9I", *left, *right, *dest, int(test), following, op)
    native.put(owner.args + 0x0C, "I", owner.code)
    native.put(owner.args + 0x1C, "B", 0)
    native.put(native.stack - 0x2DC, "I", owner.args)
    native.cpu.reg_write(UC_X86_REG_ESI, owner.actor)
    native.cpu.reg_write(UC_X86_REG_EDI, owner.args)
    native.cpu.reg_write(UC_X86_REG_EBP, native.stack)
    native.cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x500)
    native.run(0x49B0AB, 0x49B244)


class HeadSetup(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        table = load_table("msfortune", args.dump, args.data)
        cls.cases = {c["id"]: c for c in generate_scenarios(table)}
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        cls.oracle = runner.oracle
        setup.configure(cls.oracle)

    def test_setup_and_repeated_record(self):
        born, held = [], []
        ordinary = setup._setup

        def observe(manager):
            owner = manager.owner
            # The post-setup fixture already set the latch. Prove that
            # the original condition enables exactly one initialization.
            variant, = owner.fighter["moves"][20]["frames"][0]["variants"]
            self.assertFalse(owner.matches(variant["condition"], buffered=True))
            latch, = variant["script"]
            owner.dispatch([[latch[0], latch[1], [0, 0], latch[3], latch[4]]])
            self.assertTrue(owner.matches(variant["condition"], buffered=True))
            owner.dispatch(variant["script"])
            self.assertFalse(owner.matches(variant["condition"], buffered=True))
            ordinary(manager)
            body, = manager.live
            self.assertEqual((body.child, body.current, body.x, body.y), (0, 0, owner.x, owner.y))
            self.assertEqual((body.slot(0x39), body.slot(0x3A)), (1, 0))
            self.assertEqual(body.history, owner.history)
            mem = owner.native.cpu.mem_read
            self.assertEqual(struct.unpack("<2I", mem(body.actor + 0x2D4, 8)),
                             (owner.actor, manager.target.actor))
            self.assertEqual(struct.unpack("<I", mem(body.actor + 0x2E4, 4)), (owner.actor,))
            born.append(manager.side)
            dispatch = owner.dispatch

            def wider(script):
                if owner.current in (210, 211) and script is owner.move["frames"][1]["script"] and owner.repeat:
                    self.assertEqual(owner.move["frames"][1]["flags"], 0)
                    original_record(owner, script)
                    held.append((owner.current, owner.slot(0xAB)))
                else:
                    dispatch(script)

            owner.dispatch = wider

        case = self.cases["msfortune.vs-msfortune.p2.headsplosion.super.r"]
        with patch.object(setup, "_setup", observe):
            direct = list(self.oracle.run_case(case))
        self.assertEqual(born, [0, 1])
        self.assertEqual(held, [(210, i % 2) for i in range(19)] + [(211, i % 2) for i in range(3)])
        self.assertEqual(direct, list(self.oracle.run_case(case)))

    def test_all_arrangements(self):
        current = self.oracle.run_case
        setup.configure(self.oracle)
        self.assertIs(self.oracle.run_case, current)
        prefix, full = {}, {}
        count = ticks = 0
        for key, case in self.cases.items():
            if not setup.affects(case):
                continue
            with self.subTest(case=key):
                rows = list(self.oracle.run_case(case))
                self.assertEqual(len(rows), len(case["frames"]))
                ticks += len(rows)
                side = case["player"] - 1
                owner, victim = ("p2_", "") if side else ("", "p2_")
                mirror = case["opponent"] == "msfortune"
                managers = self.oracle.spawn_scene
                self.assertEqual(len(managers), 2 if mirror else 1)
                for manager in managers:
                    self.assertEqual(manager.created.count(0), 1)
                active = next(m for m in managers if m.side == side)
                if case["expected_move"] == 209 and case["intent"] != "reject":
                    first = 81
                    self.assertIn(43, active.created)
                    sample = [rows[t][owner + "move"] for t in (57, 77, 80, 81, 145, 205, 206, 316)]
                    self.assertEqual(sample, [210, 211, 211, 212, 213, 431, 52, 21])
                    self.assertEqual(rows[-1][victim + "life"], 15500)
                else:
                    first = ((144 if mirror else 145) if case["category"] == "release"
                             else (53 if mirror else 55))
                    self.assertEqual(rows[first][owner + "move"], 164)
                    self.assertEqual(rows[first - 1][owner + "hits"], 0)
                    self.assertEqual(rows[first][owner + "hits"], 1)
                    self.assertEqual(rows[first][victim + "life"], 14750)
                    self.assertEqual(rows[first][victim + "stop"], 9)
                failure = runner.outcome(case, rows)
                if case["expected_move"] == 160:
                    self.assertEqual(failure, "did not enter 160")
                    count += 1
                else:
                    self.assertIsNone(failure)
                prefix[key] = runner.key(rows[:first])
                full[key] = runner.key(rows)
        self.assertEqual((len(full), ticks, count), (56, 14232, 32))
        self.assertEqual(runner.key(sorted(prefix.items())), PREFIX)
        self.assertEqual(runner.key(sorted(full.items())), FULL)

    def test_scope(self):
        case = self.cases["msfortune.vs-filia.p1.j-headspike.special.r"]
        self.assertFalse(setup.affects(case))
        self.assertFalse(setup.affects(dict(character="filia", expected_move=209)))
        self.assertTrue(setup.affects(dict(character="msfortune", expected_move=209)))


if __name__ == "__main__":
    HeadSetup.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
