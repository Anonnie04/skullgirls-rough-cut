"""Acceptance guards for complete Marie child observations and evidence seals."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import marie_bunny_team as team


def pair():
    native, host = [], []
    for tick in range(1243):
        child = dict(child=33, move=2, record=0, ticks_left=1, pose=100,
                     x=1200.0, y=0.0, vx=0.0, vy=0.0)
        children = [child] if tick < 200 else []
        native.append(dict(tick=tick, children=children))
        host.append(dict(tick=tick, active=int(90 <= tick < 440), tag=0,
                         departing=0, entry=0, cooldown=0,
                         move=112 if tick == 800 else 21, count=len(children),
                         children=[[1,2,0,1,100,1200.0,0.0,0.0,0.0]] if children else []))
    return dict(id="control",status="confirmed",rows=native), dict(rows=host,rollback_differences=0)


class Evidence(unittest.TestCase):
    def test_child_animation_difference_cannot_receive_pass(self):
        native, host = pair()
        self.assertEqual(team.comparison(native, host)["status"], "matched")
        for field in range(1, 5):
            changed = copy.deepcopy(host)
            changed["rows"][99]["children"][0][field] += 1
            result = team.comparison(native, changed)
            self.assertEqual(result["status"], "different")
            self.assertEqual(result["animation_differences"], 1)

    def test_binary32_motion_difference_and_rollback_fail(self):
        native, host = pair()
        host["rows"][100]["children"][0][5] += .0001220703125
        result = team.comparison(native, host)
        self.assertEqual(result["physics_differences"], 1)
        self.assertEqual(result["status"], "different")
        native, host = pair(); host["rollback_differences"] = 1
        self.assertEqual(team.comparison(native, host)["status"], "different")

    def test_native_stop_and_miss_grades_survive_equal_host(self):
        for grade in ("unsupported", "unreached", "error"):
            native, host = pair(); native["status"] = grade
            self.assertEqual(team.comparison(native, host)["status"], grade)

    def test_full_host_timeline_is_required(self):
        wanted = {"control": dict(keys=team.keys(0))}
        row = "0 0 0 0 0 0 500 21 1200 0 15500 0 7"
        raw = "MARIE_BEGIN control 1243 80 0\n" + row + "\nMARIE_END control\n"
        with self.assertRaisesRegex(ValueError, "Truncated"):
            team.read_host(raw, wanted)
        with self.assertRaisesRegex(ValueError, "Missing"):
            team.read_host("", wanted)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            team.read_host(raw + raw, wanted)

    def test_observer_seal_checks_binary_and_every_input(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); exe = root / "observer.exe"; src = root / "source.cpp"
            exe.write_bytes(b"pinned binary"); src.write_bytes(b"pinned source")
            seal = root / "pins.json"
            seal.write_text(json.dumps(dict(schema=1, files={p.name:team.sha(p) for p in (exe,src)})))
            team.verify_host_pins(seal, exe)
            src.write_bytes(b"changed source")
            with self.assertRaisesRegex(ValueError, "Changed"):
                team.verify_host_pins(seal, exe)
            seal.write_text(json.dumps(dict(schema=1,files={src.name:team.sha(src)})))
            with self.assertRaisesRegex(ValueError, "absent"):
                team.verify_host_pins(seal, exe)


if __name__ == "__main__":
    unittest.main()
