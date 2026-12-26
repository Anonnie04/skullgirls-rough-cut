"""Reject changed frozen command observations and verify native cap projection."""
import argparse
import hashlib
from pathlib import Path
import struct
import sys
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import roster_command_meter as panel


class PrefixTests(unittest.TestCase):
    def test_only_new_meter_observations_may_be_added(self):
        before = [dict(tick=0, move=20, x=1200), dict(tick=1, move=153, x=1200)]
        after = [dict(r, meter=0, p2_meter=0) for r in before]
        panel.retain_previous(before, after, "throw")
        for broken in ([after[0]], [dict(after[0], x=1201), after[1]],
                       [dict(after[0], unknown=1), after[1]], [before[0], after[1]]):
            with self.assertRaises(ValueError):
                panel.retain_previous(before, broken, "throw")


class NativeCapTests(unittest.TestCase):
    native = False

    def test_original_cap_and_read_only_projection(self):
        if not self.native:
            self.skipTest("Pass --native to execute the locally supplied original cap")
        sys.path.insert(0, str(ROOT / "output/native-compare-deps"))
        import pefile
        from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
        from unicorn.x86_const import UC_X86_REG_EIP

        original = (ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe").read_bytes()
        self.assertEqual(hashlib.sha256(original).hexdigest(),
                         "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509")
        pe = pefile.PE(data=original)
        cpu = Uc(UC_ARCH_X86, UC_MODE_32)
        cpu.mem_map(pe.OPTIONAL_HEADER.ImageBase, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
        cpu.mem_write(pe.OPTIONAL_HEADER.ImageBase, pe.get_memory_mapped_image())
        cpu.mem_map(0x2000000, 0xB0000)
        wrapper = SimpleNamespace(cpu=cpu, mem_write=cpu.mem_write, mem_read=cpu.mem_read,
                                  reg_write=cpu.reg_write)

        def run(start, stop):
            cpu.emu_start(start, stop, count=1000)
            self.assertEqual(cpu.reg_read(UC_X86_REG_EIP), stop)

        native = SimpleNamespace(cpu=wrapper, run=run)
        actor = 0x2001000
        for initial, expected in ((-3., 0.), (0., 0.), (499.5, 499.5),
                                  (500., 500.), (505., 500.), (613.125, 500.)):
            with self.subTest(initial=initial):
                raw = struct.pack("<f", initial)
                cpu.mem_write(actor + 0x108, raw)
                self.assertEqual(panel.stage_meter(native, actor, observe=True), expected)
                self.assertEqual(bytes(cpu.mem_read(actor + 0x108, 4)), raw)
                self.assertEqual(panel.stage_meter(native, actor), expected)
                self.assertEqual(struct.unpack("<f", cpu.mem_read(actor + 0x108, 4))[0], expected)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--native", action="store_true")
    args, rest = parser.parse_known_args()
    NativeCapTests.native = args.native
    unittest.main(argv=[sys.argv[0], *rest])
