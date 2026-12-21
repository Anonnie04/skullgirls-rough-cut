"""Run Operation through release with a separate 1,500-tick neutral tail fixture."""

import argparse
from collections import Counter
import importlib
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from roster_inventory import load_table
import roster_operation_cinematic as cinematic
from roster_scenarios import generate_scenarios
from roster_spawn_scene import _read


runner = importlib.import_module("compare-roster")
PREFIX = "b546543fc0e6a718355c96faffb24a106bbd4517bb9087635347e943d32380c6"
FULL = "2a44e2c270a32826d681f6055461f177a929d1826700904bf1811f313c4eaf0a"


class OperationCinematic(unittest.TestCase):
    args, _ = options([])
    out = None

    def native_loop(self, child):
        """Original marker driver. Suspend at each record call and run the actual child selection."""
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EDI, UC_X86_REG_EIP,
                                       UC_X86_REG_ESI, UC_X86_REG_ESP)
        n = child.native
        cpu = getattr(n.cpu, "cpu", n.cpu)
        context = cpu.context_save()
        saved = bytes(cpu.mem_read(n.stack - 0x340, 0x350))

        def stop(raw, address, size, data):
            raw.emu_stop()

        hooks = [cpu.hook_add(UC_HOOK_CODE, stop, begin=pc, end=pc) for pc in (0x498ED1, 0x499980)]
        cpu.ctl_flush_tb()
        try:
            cpu.reg_write(UC_X86_REG_ESI, child.actor)
            cpu.reg_write(UC_X86_REG_ESP, n.stack - 0x300)
            cpu.reg_write(UC_X86_REG_EBP, n.stack)
            n.put(n.stack + 8, "I", 0)
            pc = 0x498E82
            for index in range(1024):
                cpu.emu_start(pc, 0x498ED1, count=500)
                pc = cpu.reg_read(UC_X86_REG_EIP)
                if pc == 0x498ED1:
                    self.assertEqual(cpu.reg_read(UC_X86_REG_EDI), index - 1)
                    return
                self.assertEqual((pc, cpu.reg_read(UC_X86_REG_ECX)), (0x499980, child.actor))
                sp = cpu.reg_read(UC_X86_REG_ESP)
                pc, = struct.unpack("<I", cpu.mem_read(sp, 4))
                self.assertEqual(pc, 0x498EBC if index else 0x498E8D)
                frame = cpu.context_save()
                yield
                cpu.context_restore(frame)
                cpu.reg_write(UC_X86_REG_ESP, sp + 8)
            self.fail("original marker guard did not terminate")
        finally:
            for hook in hooks:
                cpu.hook_del(hook)
            cpu.mem_write(n.stack - 0x340, saved)
            cpu.context_restore(context)
            cpu.ctl_flush_tb()

    def test_cinematic(self):
        args = self.args
        table = load_table("valentine", args.dump, args.data)
        cases = [c for c in generate_scenarios(table) if ".s-operation.super." in c["id"]]
        self.assertEqual(len(cases), 8)
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        oracle = runner.oracle
        cinematic.configure(oracle)
        registered = oracle.collision.capture
        cinematic.configure(oracle)
        self.assertIs(registered, oracle.collision.capture)
        prefixes, complete = {}, {}
        records = cinematic._records
        for case in cases:
            key = case["id"]
            side = case["player"] - 1
            owner, victim = ("p2_", "") if side else ("", "p2_")
            self.assertEqual(len(case["frames"]), 317)
            trial = dict(case, frames=case["frames"] + [[0, 0]] * 1183)
            rows, visits, flags = [], Counter(), {}

            def measured(actor, limit):
                if len(rows) != 532:
                    yield from records(actor, limit)
                    return
                check = key == "valentine.vs-valentine.p2.s-operation.super.l" and actor.child == 53
                stream = self.native_loop(actor) if check else records(actor, limit)
                count = 0
                for _ in stream:
                    count += 1
                    yield
                visits[actor.child, count] += 1
                if check:
                    # Saturate the real branch with a still-active marker
                    # and restore the observed terminal value afterward.
                    saved = actor.slot(0x3A)
                    try:
                        actor.set(0x3A, 1)
                        self.assertEqual(sum(1 for _ in self.native_loop(actor)), limit)
                        self.assertEqual(limit, 501)
                    finally:
                        actor.set(0x3A, saved)

            with patch.object(cinematic, "_records", measured):
                for row in oracle.run_case(trial):
                    tick = len(rows)
                    if tick in (324, 325, 536, 537, 538, 569, 570):
                        manager = next(m for m in oracle.spawn_scene if m.side == side)
                        flags[tick] = _read(manager.owner, 0x2C4) & 0x80020
                    rows.append(row)
            self.assertEqual(len(rows), 1500, key)
            self.assertEqual(visits, {(53, 192): 1, (54, 220): 7, (55, 220): 1, (56, 220): 1})
            self.assertEqual(flags, {324: 0, 325: 32, 536: 32, 537: 0x80020, 538: 32, 569: 32, 570: 0})
            indices = (335, 538, 570, 571, 647, 648, 679)
            self.assertEqual([rows[t][owner + "move"] for t in indices], [246, 246, 246, 247, 247, 247, 20])
            self.assertEqual([rows[t][owner + "holding"] for t in indices], [1, 1, 1, 1, 1, 0, 0])
            self.assertEqual([rows[t][owner + "hits"] for t in (537, 538, 1499)], [3, 4, 4])
            self.assertEqual([rows[t][victim + "life"] for t in (537, 538, 1499)], [14500, 10500, 10500])
            mirror = case["opponent"] == "valentine"
            self.assertEqual(rows[648][victim + "move"], 336 if mirror else 277)
            self.assertEqual((rows[648][victim + "y"], rows[648][victim + "vy"]), (169.5, 17.5))
            recovery = next(t for t in range(648, len(rows)) if rows[t][victim + "move"] == 20)
            self.assertEqual(recovery, 764 if mirror else 763)
            self.assertIsNone(runner.outcome(trial, rows))
            prefixes[key] = runner.key(rows[:317])
            complete[key] = rows
        self.assertEqual(runner.key(sorted(prefixes.items())), PREFIX)
        self.assertEqual(runner.key(sorted((k, runner.key(v)) for k, v in complete.items())), FULL)
        if self.out:
            self.out.mkdir(parents=True, exist_ok=True)
            for key, rows in complete.items():
                (self.out / (key + ".cine.extended.json")).write_bytes(runner.encode(rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--out", type=Path)
    requested, rest = parser.parse_known_args(sys.argv[1:])
    OperationCinematic.out = requested.out
    OperationCinematic.args, rest = options(rest)
    unittest.main(argv=[sys.argv[0], *rest])
