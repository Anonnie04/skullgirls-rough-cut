"""Guard the legal armor cohort, positive-action grade and original temporary pass."""
import argparse
from copy import deepcopy
from pathlib import Path
import struct
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import painwheel_armor as audit


class ArmorEvidenceTests(unittest.TestCase):
    def test_cohort_has_complete_legal_input_matrix(self):
        rows = list(audit.cases())
        self.assertEqual(audit.runner.key(rows), "6cf5f1f3cabd70e2d679164c1b701b4462ee6063e596a2f0e822ecbde361683c")
        self.assertEqual(len(rows), 56)
        self.assertEqual(sum(len(c["frames"]) for c in rows), 16800)
        groups = {}
        for c in rows:
            self.assertFalse(any(k in c for k in ("setup", "recovery_source", "source_move")))
            self.assertEqual(c["meter"], [0, 0])
            self.assertEqual(c["gap"], 95)
            actor, enemy = c["player"]-1, 2-c["player"]
            self.assertEqual(sum(row[actor] == audit.HP for row in c["frames"]), 40)
            self.assertEqual(sum(bool(row[enemy]) for row in c["frames"]), int(c["family"] != "unopposed"))
            groups.setdefault(c["family"], set()).add((c["opponent"], c["player"], c["facing_right"]))
        self.assertEqual(len(groups), 7)
        self.assertTrue(all(len(matrix) == 8 for matrix in groups.values()))

    def test_matching_frames_without_actual_armor_do_not_earn_credit(self):
        case = next(c for c in audit.cases() if c["family"] == "guard-0")
        frames = [dict(move=117, p2_move=112, stop=0, p2_stop=0, y=0, p2_y=0,
                       vy=0, p2_vy=0, holding=0, p2_holding=0, life=15500,
                       p2_life=15500, hits=0, p2_hits=0) for _ in range(300)]
        witness = [dict(armor=3, bank=0, life=15500) for _ in frames]
        for tick in range(20, 300):
            frames[tick].update(life=15200, p2_hits=1)
            witness[tick].update(armor=2, bank=300, life=15200)
        for tick in range(50, 300):
            frames[tick].update(p2_life=14300, hits=1)
        frames[-1].update(move=21, p2_move=21)
        original = dict(frames=frames, witness=witness, reason=None)
        self.assertTrue(audit.outcome(case, original)["positive"])
        for location, value in (("armor", 3), ("bank", 0), ("life", 15500)):
            changed = deepcopy(original)
            changed["witness"][20][location] = value
            self.assertFalse(audit.outcome(case, changed)["positive"])
        stopped = deepcopy(original)
        stopped["frames"][-1]["stop"] = 1
        self.assertFalse(audit.outcome(case, stopped)["positive"])
        self.assertFalse(audit.outcome(case, dict(original, reason="stopped"))["positive"])


class NativeTemporaryPass(unittest.TestCase):
    args = None

    def test_original_retains_exactly_four_float_outputs(self):
        if not self.args.native:
            self.skipTest("Use --native for the installed original x86 block")
        args = self.args
        audit.roster_native.install()
        audit.runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
        native = audit.runner.oracle.native
        actor = native.entity + 0xa000
        for trial in range(6):
            initial = [float(i + 2*trial) for i in range(0xb1)]
            initial[0x38] = 1
            native.put(actor, "177f", *initial)
            native.put(actor + 0x380, "I", native.stop)
            writes = (0x38, 0x43, 0x7b, 0x81, 0x54, 0x56, 0x5b, 0x5d)
            script = [[1, False, [0, struct.unpack("<I", struct.pack("<f", 1000+slot+trial))[0]],
                       [0, 0], [1, slot]] for slot in writes]
            point = SimpleNamespace(native=native, actor=actor, code=actor+0x4000,
                                    args=actor+0x3000, incoming=script)
            audit.armor.temporary_incoming(point)
            result = struct.unpack("<177f", native.cpu.mem_read(actor, 0xb1*4))
            expected = initial.copy()
            for slot in (0x54, 0x56, 0x5b, 0x5d):
                expected[slot] = float(1000+slot+trial)
            self.assertEqual(list(result), expected)
            self.assertEqual(struct.unpack("<I", native.cpu.mem_read(actor+0x380, 4))[0], native.stop)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", action="store_true")
    parser.add_argument("--build", type=Path, default=audit.ROOT / "build/roster-c58b")
    parser.add_argument("--exe", type=Path, default=audit.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=audit.ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=audit.ROOT / "output/native-compare-deps")
    args, rest = parser.parse_known_args()
    NativeTemporaryPass.args = args
    unittest.main(argv=[sys.argv[0], *rest])
