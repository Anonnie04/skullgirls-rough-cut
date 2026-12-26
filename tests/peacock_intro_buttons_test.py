"""Reject incomplete native selector banks and altered saved Peacock comparisons."""

from copy import deepcopy
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import peacock_intro_buttons as suite


def native_bank(sources):
    cases = {}
    singles = {1: 542, 2: 544, 4: 540, 8: 542, 16: 544, 32: 540}
    for key, (side, facing, held, seed) in suite.controls(1).items():
        command = singles.get(held >> 4, 546)
        row = [command, 0, 1, 1, 1500, 0, facing, 1, 0, 0, 1]
        rows = [row.copy() for _ in range(41 if side else 11)]
        rows[-1][-1] = 2
        cases[key] = dict(side=side, facing=facing, held=held, seed=seed,
                          command=command, rows=rows, reason=None, markers=[[7, command, 0]])
    return dict(character="peacock", sources=sources, commands=[540, 542, 544, 546],
                car=546, cases=cases, key=suite.runner.key(cases))


class PeacockIntroButtonsTest(unittest.TestCase):
    def setUp(self):
        self.sources = {"test": "original"}
        self.bank = native_bank(self.sources)

    def changed_bank(self):
        self.bank["key"] = suite.runner.key(self.bank["cases"])
        return suite.validate(self.bank, self.sources, 1)

    def test_all_masks_have_both_slots_and_facings(self):
        cases = suite.validate(self.bank, self.sources, 1)
        self.assertEqual(len(cases), 252)
        self.assertEqual({name: sum(suite.category(c["held"] >> 4) == name for c in cases.values())
                          for name in ("single", "group", "mixed")},
                         {"single": 24, "group": 32, "mixed": 196})
        for mask in range(1, 64):
            self.assertEqual({(c["side"], c["facing"]) for c in cases.values() if c["held"] == mask << 4},
                             {(0, 0), (0, 1), (1, 0), (1, 1)})

    def test_missing_and_reordered_inputs_are_rejected(self):
        last, case = self.bank["cases"].popitem()
        with self.assertRaisesRegex(ValueError, "button combinations"):
            self.changed_bank()
        self.bank["cases"] = {last: case, **self.bank["cases"]}
        with self.assertRaisesRegex(ValueError, "button combinations"):
            self.changed_bank()

    def test_native_command_and_cue_are_required(self):
        key = "peacock.p1.3.r"
        self.bank["cases"][key]["markers"] = []
        with self.assertRaisesRegex(ValueError, "original command"):
            self.changed_bank()
        self.bank = native_bank(self.sources)
        self.bank["cases"][key]["rows"][-1][-1] = 1
        with self.assertRaisesRegex(ValueError, "Incomplete handoff"):
            self.changed_bank()

    def test_group_cannot_be_relabelled_as_a_single_choice(self):
        case = self.bank["cases"]["peacock.p2.56.l"]
        case["command"] = 542
        case["markers"] = [[7, 542, 0]]
        with self.assertRaisesRegex(ValueError, "did not select Car"):
            self.changed_bank()

    def test_saved_report_and_restore_are_revalidated(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            scripts = ("roster_intro_choices", "roster_intro_native", "roster_anchors", "roster_intros",
                       "roster_intro_points", "roster_entities", "roster_umbrella_intro", "roster_hunger",
                       "peacock_intro_buttons")
            sources = dict(self.sources, **{name + ".py": "digest" for name in scripts})
            bank = native_bank(sources)
            (folder / "cases.z").write_bytes(zlib.compress(json.dumps(bank).encode()))

            def replay_host(args, slug, cases, output, restore):
                label = "restore" if restore else "normal"
                commands = [slug]
                lines = []
                for key, case in cases.items():
                    commands.append(" ".join(map(str, (key, case["side"], case["facing"], case["held"],
                                                       case["seed"], len(case["rows"]), 6 if restore else -1))))
                    lines.extend(" ".join(map(str, (key, tick, *row))) for tick, row in enumerate(case["rows"]))
                (output / (label + ".in")).write_text("\n".join(commands) + "\n", encoding="ascii")
                (output / (label + ".txt")).write_text("\n".join(lines) + "\n", encoding="ascii")
                return {key: deepcopy(case["rows"]) for key, case in cases.items()}

            argv = ["peacock_intro_buttons.py", "--build", directory, "--out", directory]
            with patch.object(suite.runner, "dependencies", return_value=self.sources.copy()), \
                    patch.object(suite.runner.filia, "digest", return_value="digest"), \
                    patch.object(suite, "run", side_effect=replay_host), patch.object(sys, "argv", argv):
                self.assertEqual(suite.main(), 0)
                argv.append("--verify-only")
                self.assertEqual(suite.main(), 0)
                report = folder / "report.json"
                saved = json.loads(report.read_bytes())
                saved["results"][0]["status"] = "different"
                report.write_text(json.dumps(saved))
                with self.assertRaisesRegex(ValueError, "Changed comparison report"):
                    suite.main()
                saved["results"][0]["status"] = "matched"
                report.write_text(json.dumps(saved))
                path = folder / "restore.txt"
                lines = path.read_text("ascii").splitlines()
                fields = lines[0].split()
                fields[-1] = "2"
                lines[0] = " ".join(fields)
                path.write_text("\n".join(lines) + "\n", encoding="ascii")
                with self.assertRaisesRegex(ValueError, "Changed comparison report"):
                    suite.main()


if __name__ == "__main__":
    unittest.main()
