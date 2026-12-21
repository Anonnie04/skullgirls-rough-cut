"""Original and optional host checks for team awards throughout ordinary throws."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from roster_inventory import load_table
from roster_reserve_tools import runner
from roster_scenarios import generate_scenarios


def cases(name, dump, data):
    for case in generate_scenarios(load_table(name, dump, data)):
        if case["category"] == "throw" and case["intent"] == "throw":
            yield dict(case, meter=[0, 0])


class CaptureMeter(unittest.TestCase):
    args, _ = options([])
    host = None

    @classmethod
    def setUpClass(cls):
        a = cls.args
        runner.init_oracle(a.exe, a.dump, a.data, a.modules, True)
        oracle = runner.oracle
        cls.game = oracle
        fields = oracle.collision.extra_fields

        def observe(first, second):
            return dict(fields(first, second), meter=first.slot(0x42), p2_meter=second.slot(0x42))

        oracle.collision.extra_fields = observe

    def test_both_teams(self):
        for name in ("parasoul", "umbrella"):
            trials = list(cases(name, self.args.dump, self.args.data))
            runner.validate(trials)
            self.assertEqual(len(trials), 24)
            if self.host is not None:
                actual = runner.host(self.host, self.args.data, trials, False)
                restored = runner.host(self.host, self.args.data, trials, True)
            seen = set()
            for c in trials:
                key = c["id"]
                with self.subTest(case=key):
                    form = key.split(".")[3]
                    self.assertIn(form, ("forward-grab", "back-grab", "air-grab"))
                    seen.add((form, c["opponent"], c["player"], c["facing_right"]))
                    frames = list(self.game.run_case(c))
                    self.assertEqual(len(frames), len(c["frames"]))
                    self.check_awards(c, frames, form == "air-grab")
                    if self.host is not None:
                        result = runner.compare(c, actual[key], restored[key], frames, None)
                        self.assertEqual(result["status"], "matched",
                                         (result.get("first"), result.get("rollback"), result.get("reason")))
            self.assertEqual(len(seen), 24)

    def check_awards(self, case, frames, airborne):
        # 19:42 and 11:42 are independent destinations in the same
        # marker. Compare both at every tick, including the entry edge.
        who = "" if case["player"] == 1 else "p2_"
        attached = [r["tick"] for r in frames if r[who + "holding"]]
        if case["character"] == "parasoul":
            entry, release = (19, 70) if airborne else (11, 69)
            changes = [(entry, 5), (release, 13 if airborne else 15)]
        else:
            entry, release = (19, 72) if airborne else (11, 76)
            changes = [(35, 4), (72, 6)] if airborne else [(11, 1), (43, 3), (76, 5)]
        self.assertEqual(attached, list(range(entry, release)))
        self.assertEqual(frames[entry][who + "move"], case["expected_move"])
        for i, r in enumerate(frames):
            value = max((v for tick, v in changes if tick <= i), default=0)
            self.assertEqual((r["meter"], r["p2_meter"]), (value, value), f"Tick {i}")


if __name__ == "__main__":
    CaptureMeter.args, rest = options(sys.argv[1:])
    if "--host" in rest:
        index = rest.index("--host")
        CaptureMeter.host = Path(rest[index + 1])
        del rest[index:index+2]
    unittest.main(argv=[sys.argv[0], *rest])
