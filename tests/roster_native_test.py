"""Independent native measurements and rejection tests for the W38 comparison."""

import json
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from roster_inventory import CHARACTERS, ROOT, load_table, records
from roster_native_audit import check_delta, check_grade
from roster_native import runner, install
import roster_incoming_gap as gap


class NativeAudit(unittest.TestCase):
    def test_reject_changes(self):
        case = dict(id="test", character="annie", player=1, frames=[1, 2])
        row = dict(p2_vx=0, p2_life=20)
        for before, after, modules in (
                ([row], [], {"roster_special_capture"}),
                ([row], [dict(row, p2_vx=5), row], {"roster_special_capture"}),
                ([row], [row, row], set()),
                ([row, row], [row, dict(row, p2_life=9)], {"roster_incoming_gap"}),
                ([row, row], [dict(row, p2_vx=2), row], {"roster_life_settlement"})):
            with self.assertRaises(ValueError):
                check_delta(case, before, after, modules)
        self.assertEqual(check_delta(case, [row], [row, row], {"roster_special_capture"}), "extended")
        self.assertEqual(check_delta(case, [row, row], [row, dict(row, p2_vx=1)],
                                     {"roster_incoming_gap"}), "corrected")

    def test_reject_regressions(self):
        old = dict(frames=4, checked=4, status="matched", observed_moves=[1],
                   reference_moves=[1], differing_fields={})
        for wrong in (dict(status="different"), dict(status="unsupported", checked=1), dict(rollback={})):
            with self.assertRaises(ValueError):
                check_grade("test", old, {**old, **wrong})

    def test_gap_scope(self):
        case = dict(player=2, character="valentine", opponent="filia", expected_move=20)
        self.assertTrue(gap.affects(case, [{"move": 20, "p2_move": 208}]))
        self.assertFalse(gap.affects(case, [{"move": 208, "p2_move": 20}]))
        self.assertTrue(gap.affects(dict(case, opponent="valentine"), [{"move": 208, "p2_move": 20}]))


class NativeReplays(unittest.TestCase):
    args, _ = options([])

    def test_reader_inventory(self):
        readers = {}
        for name in (*CHARACTERS, "filia"):
            moves = load_table(name, self.args.dump, self.args.data)["moves"]
            for move in moves:
                if any(gap.reads_gap(script) for record in records(move)
                       for part in (record, *record["variants"]) if part["hit"]
                       for script in part["hit"]["scripts"][:2]):
                    readers.setdefault(name, set()).add(move["index"])
        self.assertEqual(readers, gap.READERS)

    def test_native_resets_and_crossing(self):
        args = self.args
        install()
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        ref = runner.oracle
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_ESI
        counts = []

        def record(cpu, address, size, data):
            base = cpu.reg_read(UC_X86_REG_ESI)
            counts.append(struct.unpack("<I", cpu.mem_read(base + 0x36c, 4))[0])

        cpu = getattr(ref.native.cpu, "cpu", ref.native.cpu)
        cpu.hook_add(UC_HOOK_CODE, record, begin=0x49e099, end=0x49e099)
        cpu.hook_add(UC_HOOK_CODE, record, begin=0x49e0a3, end=0x49e0a3)
        for name, move, tick, life in (("painwheel", "c-lp-to-c-mp.cancel", 66, 14545),
                                       ("painwheel", "j-lp-to-j-mp.cancel", 71, 14425),
                                       ("valentine", "s-alphablade-h.special", 38, None),
                                       ("valentine", "j-alphablade-h.special", 42, None),
                                       ("valentine", "s-flatline.super", 76, None),
                                       ("valentine", "j-flatline.super", 84, None)):
            path = ROOT / "build/roster-full37" / name / "inputs.jsonl"
            cases = {c["id"]: c for c in map(json.loads, path.read_bytes().splitlines())}
            for player, facing in ((1, "r"), (2, "l")):
                key = f"{name}.vs-filia.p{player}.{move}.{facing}"
                case = cases[key]
                target = "p2_" if player == 1 else ""
                actor = "" if player == 1 else "p2_"
                counts.clear()
                rows = list(ref.run_case(case))
                self.assertEqual(len(rows), len(case["frames"]), key)
                if life is not None:
                    self.assertEqual(counts[:2], [1, 0], key)
                    self.assertEqual(rows[tick][target+"life"], life, key)
                else:
                    self.assertGreaterEqual(rows[tick][actor+"record"], 12, key)
                    self.assertFalse(rows[tick][actor+"active"], key)
                    if "flatline" in move:
                        self.assertTrue(any(f[actor + "move"] in (221, 225) for f in rows), key)


if __name__ == "__main__":
    unittest.main()
