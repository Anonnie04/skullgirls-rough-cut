"""Check the original air grab viewport copy independently of host coordinates."""
import importlib
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
import roster_air_camera as camera
from roster_inventory import load_table
from roster_scenarios import generate_scenarios


runner = importlib.import_module("compare-roster")
AIR = "3efd3ab31a87507658cee3b4aa6ddbbca21fac506757070d988543af56b3765f"


class AirCamera(unittest.TestCase):
    args, _ = options([])

    def test_camera_slots(self):
        args = self.args
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        oracle = runner.oracle
        camera.configure(oracle)
        participants = oracle.collision.participants
        camera.configure(oracle)
        self.assertIs(participants, oracle.collision.participants)
        hook = camera._select
        copies, evidence = [], {}

        def observed(owner, select):
            if not owner.holding:
                return hook(owner, select)
            cpu = owner.native.cpu
            scene, = struct.unpack("<I", cpu.mem_read(0xC5EA4C, 4))
            left, right, bottom, top = struct.unpack("<4f", cpu.mem_read(scene + 0x23C, 16))

            def before_scan():
                slots = tuple(owner.slot(index) for index in (15, 16, 17, 18))
                self.assertEqual(slots, (left, right, top, bottom))
                self.assertGreater(right, left)
                copies.append(slots)
                return select()

            return hook(owner, before_scan)

        with patch.object(camera, "_select", observed):
            for name in sorted(camera.CHARACTERS):
                table = load_table(name, args.dump, args.data)
                for case in generate_scenarios(table):
                    ident = case["id"]
                    if ".air-grab.throw." not in ident:
                        continue
                    with self.subTest(case=ident):
                        copies.clear()
                        frames = list(oracle.run_case(case))
                        self.assertTrue(camera.affects(case, frames))
                        self.assertEqual(len(frames), 177)
                        self.assertTrue(copies)
                        self.assertTrue(all(0 <= row[k] <= 3750 for row in frames for k in ("x", "p2_x")))
                        evidence[ident] = runner.key(frames)
        self.assertEqual(len(evidence), 24)
        self.assertEqual(runner.key(sorted(evidence.items())), AIR)

    def test_scope(self):
        for name, attempt in (("beowulf", 176), ("blackdahlia", 149), ("eliza", 162)):
            case = dict(character=name, opponent="filia", player=2)
            self.assertTrue(camera.affects(case, [dict(p2_move=attempt)]))
            self.assertTrue(camera.affects(case, [dict(p2_holding=1)]))
            self.assertTrue(camera.affects(dict(case, source_move=attempt), [dict(p2_move=21)]))
            self.assertFalse(camera.affects(case, [dict(move=attempt, p2_move=21)]))
            self.assertTrue(camera.affects(dict(case, opponent=name), [dict(move=attempt, p2_move=21)]))
        self.assertFalse(camera.affects(dict(character="filia"), [dict(holding=1)]))


if __name__ == "__main__":
    AirCamera.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
