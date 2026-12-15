"""Paired projectile controls. Optionally compare the host and its rollback replay."""

import argparse
import importlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from filia_original import options
from filia_reference import UnsupportedTransition
from roster_reference import RosterReference
import roster_spawn_shots as shots

runner = importlib.import_module("compare-roster")

# Move, child, P1 right-facing command, birth tick, first-contact ticks
# (mirror and Filia), victim stop, final life.
PROBES = {
    "fukua": (161, 2, (4, 6, 34), 18, (33, 33), 9, 14900),
    "double": (158, 51, (1, 5, 4, 6, 34), 20, (33, 33), 8, 14850),
    "valentine": (175, 34, (4, 6, 34), 23, (40, 41), 8, 15200),
    "painwheel": (183, 27, (4, 6, 34), 35, (56, 58), 12, 15150),
    "squigly": (285, 66, (4, 5, 385), 63, (74, 74), 4, 13760),
}


def case(name, opponent="filia", side=1, right=True, *, command=None, tail=None, gap=None):
    move, _, default, *_ = PROBES[name]
    command = command or default
    if right != (side == 1):
        command = [value ^ 3 if value & 3 else value for value in command]
    if tail is None:
        tail = 310 if name == "squigly" else 155
    keys = [0] * 4 + list(command) + [0] * tail
    return dict(id=f"{name}.vs-{opponent}.p{side}.shot.{int(right)}", character=name,
                opponent=opponent, player=side, facing_right=right, expected_move=move, intent="move",
                gap=gap or (450 if name == "squigly" else 780), meter=[500, 500],
                frames=[(k, 0) if side == 1 else (0, k) for k in keys])


class Routing(unittest.TestCase):
    def test_exact_stops(self):
        for name, pairs in shots.SPAWNS.items():
            for move, child in pairs:
                stop = f"tick 18, {name} child {child} in move {move}"
                self.assertTrue(shots.affects(dict(character=name), [], stop))
                for unrelated in (None, stop + "0", stop + ": interrupted", "tick 17, simultaneous strikes"):
                    self.assertFalse(shots.affects(dict(character=name), [], unrelated))
                self.assertFalse(shots.affects(dict(character="filia"), [], stop))
        self.assertFalse(shots.affects(dict(character="squigly"), [],
                                       "tick 10, squigly post-contact child 89 in move 125"))


class StrikingChildren(unittest.TestCase):
    args, _ = options([])
    host = None

    @classmethod
    def setUpClass(cls):
        args = cls.args
        # Count x86 instructions so a scheduler pause during other sweeps
        # cannot expire this test's shared emulated processor.
        cls.engine = RosterReference(args.exe, args.dump, args.data, args.modules)
        runner.configure(cls.engine)
        runner.extensions.configure(cls.engine)
        runner.spawns.configure(cls.engine)

    def trace(self, trial):
        events = {}

        def sample(tick, side, bodies):
            self.assertEqual(side + 1, trial["player"])
            events[tick] = bodies

        shots.configure(self.engine, observe=sample)
        rows = list(self.engine.run_case(trial))
        self.assertEqual(len(rows), len(trial["frames"]))
        return rows, events

    def test_absolute_input_matrix(self):
        trials = [case(name, opponent, side, right) for name in PROBES
                  for opponent in (name, "filia") for side in (1, 2) for right in (False, True)]
        self.assertEqual((len(trials), sum(len(t["frames"]) for t in trials)), (40, 7736))
        if self.host:
            actual = runner.host(self.host, self.args.data, trials, False)
            restored = runner.host(self.host, self.args.data, trials, True)
        for trial in trials:
            key = trial["id"]
            with self.subTest(key=key):
                name = trial["character"]
                move, child, _, birth, ticks, stop, life = PROBES[name]
                source, victim = ("", "p2_") if trial["player"] == 1 else ("p2_", "")
                rows, events = self.trace(trial)
                self.assertEqual(min(events), birth)
                self.assertEqual(rows[birth][source + "move"], move)
                self.assertEqual(events[birth][0]["child"], child)
                first = ticks[int(trial["opponent"] == "filia")]
                expected = [74, 87, 100, 113, 126] if name == "squigly" else [first]
                contacts = [t for t in range(1, len(rows))
                            if rows[t][source + "hits"] > rows[t - 1][source + "hits"]]
                self.assertEqual(contacts, expected)
                for tick in expected:
                    self.assertEqual(rows[tick][victim + "stop"], stop)
                    self.assertLess(rows[tick][victim + "life"], rows[tick - 1][victim + "life"])
                self.assertEqual(rows[-1][victim + "life"], life)
                self.assertEqual(rows[-1][source + "blocked"], 0)
                if self.host:
                    result = runner.compare(trial, actual[key], restored[key], rows, None)
                    self.assertEqual(result["status"], "matched", result.get("first") or result.get("rollback"))

    def test_first_success_per_target(self):
        rows, events = self.trace(case("valentine", command=(4, 6, 50), tail=85))
        self.assertEqual(len(events[55]), 8)
        self.assertTrue(all(s["child"] == 39 and s["record"] == -1 for s in events[55]))
        self.assertEqual([rows[t]["hits"] for t in range(77, 86)], list(range(9)))
        self.assertEqual(rows[85]["p2_life"], 12619)

    def test_distinct_repeated_descriptors(self):
        rows, _ = self.trace(case("fukua", command=(4, 6, 50), tail=90))
        self.assertEqual([i for i in range(1, len(rows)) if rows[i]["hits"] > rows[i - 1]["hits"]],
                         [59, 65, 71, 77])
        self.assertEqual((rows[59]["p2_move"], rows[59]["p2_stop"], rows[77]["p2_life"]),
                         (290, 16, 12875))

    def test_reject_opposing_children_and_reset(self):
        control = case("fukua", tail=44)
        expected = self.trace(control)
        pair = case("fukua", "fukua", tail=30)
        pair["frames"][4:7] = [(4, 4), (6, 5), (34, 33)]
        with self.assertRaisesRegex(UnsupportedTransition, "opposing child"):
            list(self.engine.run_case(pair))
        self.assertEqual(self.trace(control), expected)


if __name__ == "__main__":
    StrikingChildren.args, remaining = options(sys.argv[1:])
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--host", type=Path)
    selected, remaining = parser.parse_known_args(remaining)
    StrikingChildren.host = selected.host
    unittest.main(argv=[sys.argv[0], *remaining])
