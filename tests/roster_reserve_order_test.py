"""Check grounded reserve pointer order and the unpaused release boundary."""

import json
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from filia_original import options
from roster_fast import FastRosterReference
import roster_reserve_order as order
import roster_reserve_recovery as fixture
from roster_reserve_tools import runner


class ReserveOrder(unittest.TestCase):
    args, _ = options([])
    previous = reports = None

    def test_original_visits(self):
        a = self.args
        game = FastRosterReference(a.exe, a.dump, a.data, a.modules)
        game.native.set_floor(64)
        for name, ordinal, move, behind, release, pause in (
                ("squigly", 2, 140, 725, 36, 12), ("squigly", 5, 141, 215, 44, 12),
                ("eliza", 3, 150, 725, 165, 10), ("eliza", 6, 151, 215, 162, 10)):
            for side, rival in ((0, name), (1, "filia")):
                c = dict(character=name, player=side+1, opponent=rival, right=side == 0,
                         probe="throw", ordinal=ordinal, target=move, behind=behind, gap=95,
                         intent="grab", defense=-1)
                with self.subTest(character=name, ordinal=ordinal, player=side+1):
                    self.check_visits(game, c, release, pause)

    def check_visits(self, game, c, release, pause):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EDI,
                                       UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP)
        native = game.native
        raw, bp = native.cpu.cpu, native.stack
        ordinary = fixture._actors
        bodies = captured = None

        def actors(*args):
            nonlocal bodies
            owner, source, lead, victim = ordinary(*args)
            bodies = [lead, victim, owner] if c["player"] == 1 else [victim, lead, owner]
            advance = owner.advance

            def record(mask):
                nonlocal captured
                held = owner.holding
                row = advance(mask)
                if held and not owner.holding:
                    captured = [bytes(raw.mem_read(p.actor, 0x400)) for p in bodies]
                return row

            owner.advance = record
            return owner, source, lead, victim

        result = {"frames": []}
        with patch.object(fixture, "_actors", actors):
            order.measure(game, c, result)
        self.assertNotIn("unreached", result)
        self.assertEqual(result["unlinked"], release)
        successor = game.table(c["character"]).moves[order.OWNERS[c["character"]]]["successor"]
        self.assertEqual(result["write"], dict(tick=release+1, move=successor,
                                                before=0, after=pause, owner=pause))
        rows = result["frames"]
        self.assertEqual((rows[release-1]["holding"], rows[release]["holding"]), (1, 0))
        self.assertNotEqual(rows[release]["p2_y"], rows[release+1]["p2_y"])
        for row in rows[release+2:release+pause+2]:
            self.assertEqual(row["p2_y"], rows[release+1]["p2_y"])
        self.assertIsNotNone(captured)
        for p, data in zip(bodies, captured, strict=True):
            raw.mem_write(p.actor, data)
        addresses = [p.actor for p in bodies]
        table = native.entity + 0x82000
        old = bytes(raw.mem_read(0xc6e0f8, 8))
        native.put(table, "3I", *addresses)
        native.put(0xc6e0f8, "II", table, table+12)
        raw.mem_write(bp - 0x500, bytes(0x500))
        raw.mem_write(bp - 0xb4, bytes(bodies[0].neutral*2))
        for reg, value in ((UC_X86_REG_EBP, bp), (UC_X86_REG_ESP, bp - 0x400),
                           (UC_X86_REG_ECX, table), (UC_X86_REG_EDX, 0),
                           (UC_X86_REG_EDI, bodies[-1].viewport.base)):
            raw.reg_write(reg, value)
        native.put(bp-0x178, "I", bodies[-1].viewport.base)
        native.put(bp-0x128, "I", 0)
        visits = []

        def callback(cpu, pc, size, unused):
            sp = cpu.reg_read(UC_X86_REG_ESP)
            actor, = struct.unpack("<I", cpu.mem_read(sp, 4))
            visits.append((pc, actor))
            if actor == addresses[-1]:
                cpu.reg_write(UC_X86_REG_EIP, native.stop)
            else:
                # Observe only queue traversal. Do not advance either
                # fighter a second time inside this independent check.
                cpu.reg_write(UC_X86_REG_ESP, sp + 20)
                cpu.reg_write(UC_X86_REG_EIP, pc + size)

        raw.ctl_flush_tb()
        hooks = [raw.hook_add(UC_HOOK_CODE, callback, begin=pc, end=pc)
                 for pc in (0x58c103, 0x58c1a8)]
        try:
            native.run(0x58c040, native.stop)
        finally:
            for hook in hooks:
                raw.hook_del(hook)
            raw.mem_write(0xc6e0f8, old)
            raw.ctl_flush_tb()
        self.assertEqual(visits, [(0x58c103, actor) for actor in addresses])

    def test_original_prefixes(self):
        if self.previous is None or self.reports is None:
            self.skipTest("Provide --previous and --reports for the 96-case comparison")

        def read(folder, slug):
            report = json.loads((folder / (slug+".json")).read_bytes())
            rows = list(map(json.loads, (folder / (slug+".jsonl")).read_bytes().splitlines()))
            self.assertEqual(runner.key(rows), report["reference_key"])
            original = json.loads((folder / report["reference_file"]).read_bytes())
            self.assertEqual(set(original), {c["id"] for c in rows})
            return {c["id"]: c for c in rows if c["probe"] == "throw"}, original

        for name in order.OWNERS:
            cases, old = read(self.previous, name)
            inputs, new = read(self.reports, name)
            self.assertEqual(len(inputs), 48)
            self.assertEqual(inputs, cases)
            self.assertEqual(set(new), set(inputs))
            for key, c in inputs.items():
                with self.subTest(case=key):
                    for probe in (old[key], new[key]):
                        self.assertNotIn("reason", probe)
                        self.assertNotIn("unreached", probe)
                    before, after = old[key]["frames"], new[key]["frames"]
                    self.assertEqual(len(before), len(after))
                    if c["intent"] == "tech-last":
                        self.assertEqual(before, after)
                        self.assertNotIn("write", new[key])
                    else:
                        start = new[key]["unlinked"] + 1
                        self.assertEqual(before[:start], after[:start])
                        self.assertNotEqual(before[start], after[start])
                        self.assertEqual(new[key]["write"]["tick"], start)


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("--previous", type=Path)
    p.add_argument("--reports", type=Path)
    locations, remaining = p.parse_known_args()
    ReserveOrder.previous, ReserveOrder.reports = locations.previous, locations.reports
    ReserveOrder.args, rest = options(remaining)
    unittest.main(argv=[sys.argv[0], *rest])
