"""Keep Star Power resource continuity separate from exact team timing parity."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("star_team_proof", Path(__file__).with_name("annie_star_team_test.py"))
proof = importlib.util.module_from_spec(spec)
spec.loader.exec_module(proof)


def fixture(*, lost=False, restored=True):
    frames = [dict(tick=tick, gauge=10.0, role=1, move=499) for tick in range(908)]
    frames[596]["gauge"] = 9.75
    frames[-1]["gauge"] = 8.0
    original = dict(id="annie.p1.star.vs-annie.l", player=1, right=False, opponent="annie", rows=frames)
    lines = [f"ANNIE_STAR_TEAM 1 0 annie 10 {0 if lost else 8.25} 1 {0 if lost else 1} 908 {0 if lost else 1} {int(restored)} 1",
             "TRACE_BEGIN 1 0 annie"]
    for tick in range(307, 908):
        returned = tick >= 591
        value = (0 if lost else 9.75) if returned else 10.0
        if tick == 907:
            value = 0 if lost else 8.25
        row = [tick, int(not returned), 0, 0, 0, 0, 499, value, int(not lost or not returned), 200, 1200, 0]
        lines.append(" ".join(map(str, row)))
    lines.append("TRACE_END")
    return [original], "\n".join(lines)


class StarTeamGradingTests(unittest.TestCase):
    def test_resource_preservation_never_closes_a_different_ending(self):
        rows, text = fixture()
        row, = proof.host(rows, text)
        self.assertEqual(row["continuity_status"], "matched")
        self.assertEqual(row["status"], "different")
        self.assertEqual(row["resumed_counter_control"]["host_resume_tick"], 591)
        self.assertEqual(row["resumed_counter_control"]["native_step_tick"], 596)

    def test_lost_manager_remains_a_separate_failure(self):
        rows, text = fixture(lost=True)
        row, = proof.host(rows, text)
        self.assertEqual(row["continuity_status"], "different")
        self.assertEqual(row["status"], "different")

    def test_restoration_and_complete_frame_sequence_are_required(self):
        rows, text = fixture(restored=False)
        with self.assertRaises(ValueError):
            proof.host(rows, text)
        rows, text = fixture()
        with self.assertRaises(ValueError):
            proof.host(rows, "\n".join(line for line in text.splitlines() if not line.startswith("600 ")))


if __name__ == "__main__":
    unittest.main()
