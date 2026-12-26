"""Keep scoped Windows evidence separate from the historical mixed suite."""
from collections import Counter
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location("windows_evidence", Path(__file__).with_name("roster_windows_test.py"))
proof = importlib.util.module_from_spec(spec)
spec.loader.exec_module(proof)


class WindowsScopeTests(unittest.TestCase):
    def test_historical_and_scoped_selections_cannot_substitute(self):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "windows.log"
            for scoped in (False, True):
                selected = set(proof.SELECTED)
                if scoped:
                    selected.remove("peacock-interceptions")
                    selected.add("roster-interceptions")
                log.write_text("\n".join(f"Test #{i}: {name} ... Passed" for i, name in enumerate(sorted(selected)))
                               + "\n100% tests passed, 0 tests failed out of 30\n", encoding="utf-8")
                self.assertEqual(Counter(proof.controls(log, roster_scope=scoped)), Counter(selected))
                with self.assertRaises(ValueError):
                    proof.controls(log, roster_scope=not scoped)

    def test_scoped_native_evidence_binds_inputs_counts_and_binary(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            trace, runner, report = (folder / name for name in ("guards.trace", "runner.exe", "guards.json"))
            runner.write_bytes(b"verified runner fixture")
            samples = [(t, 210, i) for t in (0, 5) for i in range(31, 35)]
            samples += [(t, (t - 10) % 3, i) for t in range(10, 46) for i in range(16)]
            trace.write_text("\n".join(" ".join(map(str, row)) for row in samples), encoding="utf-8")
            row = dict(scope="Parasoul mirror and Filia helper contacts", trials=0, helper_trials=38,
                       helper_pairs=584, interceptions=260, protected_points=160, mismatches=0,
                       sha256="c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509",
                       runner_sha256=proof.sha(runner), trace_sha256=proof.sha(trace), examples=[])
            row.update(dict.fromkeys(("pairs", "ordered_checks", "wish_trials", "wish_captures", "lenny_contacts",
                                      "bubble_samples", "life_cases", "filia_scenarios", "filia_pairs", "filia_trials",
                                      "assist_scenarios", "attacker_scenarios", "strike_scenarios", "clashes"), 0))
            report.write_text(json.dumps(row), encoding="utf-8")
            self.assertEqual(proof.interceptions(report, trace, runner)["deferred"], "peacock-interceptions")
            for change in (dict(trials=36), dict(helper_trials=37), dict(helper_pairs=583),
                           dict(mismatches=1), dict(runner_sha256="other"), dict(trace_sha256="other")):
                report.write_text(json.dumps(dict(row, **change)), encoding="utf-8")
                with self.assertRaises(ValueError):
                    proof.interceptions(report, trace, runner)
            # Even a newly signed trace must retain the exact observed sample matrix.
            trace.write_text(trace.read_text() + "\n0 210 31", encoding="utf-8")
            report.write_text(json.dumps(dict(row, trace_sha256=proof.sha(trace))), encoding="utf-8")
            with self.assertRaises(ValueError):
                proof.interceptions(report, trace, runner)


if __name__ == "__main__":
    unittest.main()
