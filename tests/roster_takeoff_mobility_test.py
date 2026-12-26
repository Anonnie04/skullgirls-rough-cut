"""Preserve the unseeded movement matrix and original intent grades."""
import copy
import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_takeoff_mobility as probe


def rows(slug, *, double=True):
    family = "doublejump-neutral" if double else "jump-neutral"
    return [dict(id=f"{slug}.vs-{opponent}.p{player}.{family}.movement.{'r' if right else 'l'}",
                 character=slug, opponent=opponent, player=player, facing_right=right,
                 source=0, primary_target=1, expected_move=2, category="movement", requires="",
                 gap=1300, meter=[500, 500], intent="move", frames=[[0, 0]])
            for opponent in (slug, "filia") for player in (1, 2) for right in (True, False)]


def table(slug, *, available=1, ordinary=True):
    initial = [0]*0xb1
    initial[0x7c] = available
    names = ["JumpRise_N"] + (["DoubleJump_Start"] if ordinary else []) + ["DoubleJumpRise_N"]
    return dict(entity_name=slug.title(), initial=initial,
                moves=[dict(index=i, name=name) for i, name in enumerate(names)])


class MobilityCases(unittest.TestCase):
    def test_frozen_positive_expectations_and_assignment_matrix(self):
        source = rows("peacock")
        preserved = copy.deepcopy(source)
        inputs = list(probe.cases(table("peacock"), source))
        self.assertEqual(source, preserved)
        self.assertEqual(len(inputs), 8)
        for case, basis in zip(inputs, source, strict=True):
            self.assertEqual((case["source"], case["primary_target"], case["expected_move"]),
                             (basis["source"], basis["primary_target"], basis["expected_move"]))
            actor = case["player"]-1
            self.assertEqual([frame[actor] for frame in case["frames"]], [0]*4+[8]*3+[0, 8]+[0]*100)
            self.assertFalse(any(frame[1-actor] for frame in case["frames"]))
            self.assertEqual(case["basis_case"], basis["id"])
            self.assertEqual(case["command_tick"], 8)
            self.assertEqual(case["intent"], basis["intent"])
            self.assertEqual(case["basis_kind"], "frozen-doublejump")
            self.assertNotIn("setup", case)

    def test_disabled_default_is_not_replaced_with_a_jump(self):
        inputs = list(probe.cases(table("parasoul", available=0), rows("parasoul", double=False)))
        self.assertEqual(len(inputs), 8)
        self.assertTrue(all(case["default_air_jumps"] == 0 and
                            case["basis_kind"] == "disabled-authored-doublejump" and
                            case["intent"] == "move" for case in inputs))
        self.assertTrue(all(case["primary_target"] == 1 and case["expected_move"] == 2 for case in inputs))

    def test_absent_ordinary_link_is_an_explicit_negative_probe(self):
        inputs = list(probe.cases(table("umbrella", ordinary=False), rows("umbrella", double=False)))
        self.assertTrue(all(case["basis_kind"] == "no-ordinary-doublejump-link" and
                            case["primary_target"] == case["expected_move"] == 1 for case in inputs))

    def test_incomplete_or_duplicate_assignments_are_rejected(self):
        source = rows("peacock")
        with self.assertRaisesRegex(ValueError, "eight-way"):
            list(probe.cases(table("peacock"), source[:-1]))
        source[-1] = source[0]
        with self.assertRaisesRegex(ValueError, "assignments"):
            list(probe.cases(table("peacock"), source))

    def test_equal_miss_keeps_unreached_grade(self):
        case = next(probe.cases(table("parasoul", available=0), rows("parasoul", double=False)))
        frames = [dict(tick=i, move=0, p2_move=0, life=15500, p2_life=15500,
                       hits=0, blocked=0, holding=0, p2_hits=0, p2_blocked=0, p2_holding=0)
                  for i in range(len(case["frames"]))]
        result = probe.runner.compare(case, frames, frames, frames, None)
        self.assertEqual(result["status"], "unreached")
        self.assertTrue(probe.gameplay_match(result))
        changed = copy.deepcopy(frames)
        changed[8]["move"] = 2
        result = probe.runner.compare(case, changed, changed, frames, None)
        self.assertEqual(result["status"], "different")
        self.assertFalse(probe.gameplay_match(result))


def saved(before, after):
    old, new = (json.loads((folder / "summary.json").read_bytes()) for folder in (before, after))
    require = probe.check
    require(old["simulator_sha256"] == "88fe3737ae7a586d3eedec7531d42672ddfd2a6aeee5b4a9bf8386a8668348c9",
            "Changed frozen W56 host")
    for key, expected in (("cases", 136), ("checked", 14824), ("rollback_differences", 0),
                          ("inputs_sha256", "41212fb690742cc4db5163b4a78ff56128f6b947e6604f581d3d48449dd56deb")):
        require(old[key] == new[key] == expected, "Changed mobility " + key)
    require(old["reference_keys"] == new["reference_keys"] and
            set(new["reference_keys"]) == set(probe.CHARACTERS) and
            old["frozen_inputs_sha256"] == new["frozen_inputs_sha256"], "Changed original mobility cohort")
    require(old["counts"] == {"matched": 32, "unreached": 64, "different": 40}, "Changed frozen mobility findings")
    require(new["counts"] == {"matched": 72, "unreached": 64}, "Open mobility findings")
    totals, repaired = Counter(), set()
    for slug in probe.CHARACTERS:
        a, b = (json.loads((folder / slug / "report.json").read_bytes()) for folder in (before, after))
        require((before / slug / "inputs.jsonl").read_bytes() == (after / slug / "inputs.jsonl").read_bytes(),
                slug + " changed inputs")
        for field in ("reference_hashes", "reference_key", "inputs_sha256", "cases", "frames", "checked"):
            require(a[field] == b[field], slug + " changed " + field)
        require(b["simulator_sha256"] == new["simulator_sha256"] and b["cases"] == 8 and
                b["frames"] == b["checked"] == 872 and not b["rollback_differences"], slug + " incomplete new playback")
        require(len(a["results"]) == len(b["results"]) == 8, slug + " changed results")
        for previous, current in zip(a["results"], b["results"], strict=True):
            for field in ("id", "reference_file", "reference_sha256", "selections", "command"):
                require(previous[field] == current[field], slug + " changed native " + field)
            require(probe.gameplay_match(current), current["id"] + " incomplete agreement")
            if previous["status"] == "different":
                require(previous["first"]["tick"] == 8 and current["status"] == "matched",
                        current["id"] + " changed repair boundary")
                repaired.add(slug)
            else:
                require(previous["status"] == current["status"], current["id"] + " changed original grade")
                if previous["status"] == "unreached":
                    require(previous["outcome_error"] == current["outcome_error"], current["id"] + " lost miss annotation")
            totals[current["status"]] += 1
    require(repaired == {"msfortune", "double", "fukua", "robofortune", "marie"}, "Changed affected fighters")
    require(dict(totals) == new["counts"], "Changed aggregate mobility grades")
    print("Verified 40 takeoff mobility repairs, 32 retained actions and 64 retained original misses over 14,824 ticks")


if __name__ == "__main__":
    if "--before" in sys.argv:
        cli = argparse.ArgumentParser(description=__doc__)
        cli.add_argument("--before", type=Path, required=True)
        cli.add_argument("--after", type=Path, required=True)
        args = cli.parse_args()
        saved(args.before, args.after)
    else:
        unittest.main()
