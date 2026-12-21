"""A filtered or historical report must retain the evidence for each pass."""

import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_open
from roster_status import gameplay_match, gameplay_report, measured_summary, open_cases, read_report


class RosterStatus(unittest.TestCase):
    def test_survey_notes_never_change_saved_grades(self):
        a, b = self.results
        a.update(status="unreached", outcome_error="did not enter 224", reference_moves=[20],
                 reference_reached=False, observed_moves=[20], differing_fields={})
        b.update(status="unsupported", reason="missing successful at-threshold control",
                 differing_fields={})
        self.doc.update(simulator_sha256="2" * 64, counts={"unreached": 1, "unsupported": 1},
                        matched_frames=0, categories={"meter-path": {"unreached": 1, "unsupported": 1}})
        survey = self.read()
        display, notes = gameplay_report(survey)
        self.assertEqual(display["counts"], {"matched": 2})
        self.assertEqual(display["matched_frames"], 4)
        self.assertEqual([r["id"] for r in notes], ["higher", "lower"])
        self.assertEqual(open_cases(self.root, display), [])
        self.assertEqual(survey["counts"], {"unreached": 1, "unsupported": 1})
        self.assertEqual(survey["results"][0]["status"], "unreached")

    def test_gameplay_requires_every_frame_and_rollback(self):
        row = dict(self.results[0], status="unreached", differing_fields={}, outcome_error="no block")
        self.assertTrue(gameplay_match(row))
        for change in (dict(checked=1), dict(first={"tick": 1}), dict(rollback={"tick": 1}),
                       dict(differing_fields={"x": 1}), dict(observed_moves=[21]),
                       dict(status="different"), dict(status="error"),
                       dict(status="unsupported", reason="tick 1, character callback"),
                       dict(status="unsupported", reason="missing successful at-threshold control", checked=1)):
            with self.subTest(change=change):
                self.assertFalse(gameplay_match(dict(row, **change)))

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.folder = self.root / "parasoul"
        self.folder.mkdir()
        base = dict(character="parasoul", opponent="filia", player=2, facing_right=False,
                    expected_move=224, category="meter-path", gap=780, frames=[[0, 4], [0, 386]])
        self.cases = [dict(base, id="higher", intent="move", meter=[500, 100]),
                      dict(base, id="lower", intent="reject", meter=[500, 98],
                           control_id="higher", control_meter=100)]
        self.results = []
        for c in self.cases:
            moves = [20, 224] if c["intent"] == "move" else [20, 115]
            self.results.append(dict(c, frames=2, checked=2, reason=None, hits=0, blocked=0,
                                     status="matched", reference_moves=moves, observed_moves=moves,
                                     reference_reached=224 in moves))
        self.doc = dict(character="parasoul", counts={"matched": 2}, cases=2, checked=4,
                        frames=4, categories={"meter-path": {"matched": 2}},
                        matched_frames=4, rollback_differences=0, results=self.results)

    def read(self):
        stream = b"".join(json.dumps(c).encode() + b"\n" for c in self.cases)
        (self.folder / "inputs.jsonl").write_bytes(stream)
        self.doc["inputs_sha256"] = hashlib.sha256(stream).hexdigest()
        (self.folder / "report.json").write_text(json.dumps(self.doc), encoding="utf-8")
        return read_report(self.root, "parasoul", self.cases)

    def invalid(self, record, changes):
        for key, bad in changes.items():
            with self.subTest(key=key):
                old = record.copy()
                record[key] = bad
                with self.assertRaises(ValueError):
                    self.read()
                record.clear()
                record.update(old)

    def test_filtered_legacy_and_current(self):
        self.assertEqual(self.read(), self.doc)
        self.doc["comparator_sha256"] = "a" * 64
        self.assertEqual(self.read(), self.doc)

    def test_wrong_target_or_claimed_result(self):
        self.invalid(self.results[0], dict(expected_move=220, observed_moves=[20], reference_reached=False,
                                           differing_fields={"pose": 1}, reason="missing reference", checked=1))

    def test_missing_or_mismatched_control(self):
        self.invalid(self.cases[1], dict(control_id="missing", meter=[500, 100], control_meter=99,
                                        frames=[[0, 0], [0, 386]], gap=700))

    def test_unverified_control(self):
        self.results[0]["status"] = "different"
        self.doc.update(counts={"matched": 1, "different": 1}, matched_frames=2)
        self.doc["categories"]["meter-path"] = self.doc["counts"]
        with self.assertRaises(ValueError):
            self.read()

    def test_missing_contact(self):
        self.cases[1]["intent"] = self.results[1]["intent"] = "hit"
        self.results[1].update(reference_reached=True, observed_moves=[224], reference_moves=[224])
        with self.assertRaises(ValueError):
            self.read()

    def test_overstated_summary(self):
        self.invalid(self.doc, dict(matched_frames=5, checked=6, rollback_differences=2, categories={}))

    def test_ledger_totals_keep_open_cases_separate(self):
        matched = dict(self.doc, simulator_sha256="1" * 64)
        open_cases = dict(simulator_sha256="2" * 64, cases=3, checked=12, matched_frames=0,
                          rollback_differences=1, counts=dict(unsupported=1, different=1, unreached=1),
                          results=[dict(status="unsupported", category="super", reason="tick 4, fukua child 2"),
                                   dict(status="different", category="movement", checked=6),
                                   dict(status="unreached", category="movement", checked=2)])
        summary = " ".join(measured_summary([matched, open_cases]))
        for expected in ("2 matches out of 5", "40.0%", "16 frames", "3 open cases", "child requests (1)",
                         "2 inputs over 8 frames", "on the builds listed below"):
            self.assertIn(expected, summary)
        self.assertNotIn("11111111", summary)

    def test_index_with_no_differences(self):
        observer = self.root / ("filia-trace.exe" if sys.platform == "win32" else "filia-trace")
        observer.write_bytes(b"trace")
        for row in self.results:
            row["differing_fields"] = {}
        self.doc["simulator_sha256"] = hashlib.sha256(observer.read_bytes()).hexdigest()
        report = self.read()
        (self.root / "parasoul.jsonl").write_bytes((self.folder / "inputs.jsonl").read_bytes())
        self.assertIn("Every original trace", " ".join(measured_summary([report], gameplay=True)))
        with patch.object(roster_open, "CHARACTERS", ["parasoul"]):
            closed = roster_open.render(self.root, self.root, self.root)
            self.assertIn("queue is empty", closed)
            self.assertNotIn("$id =", closed)
            self.results[1].update(status="unsupported", checked=1, reason="tick 1, character callback")
            counts = dict(matched=1, unsupported=1)
            self.doc.update(checked=3, matched_frames=2, counts=counts, categories={"meter-path": counts})
            self.read()
            pending = roster_open.render(self.root, self.root, self.root)
            self.assertNotIn("queue is empty", pending)
            self.assertIn("$id = 'lower'", pending)

    def test_empty_and_single_version_ledger(self):
        self.assertIn("No complete reports", measured_summary([])[0])
        report = dict(self.doc, simulator_sha256="3" * 64)
        self.assertIn("33333333", measured_summary([report])[0])

    def test_earlier_mismatch_and_meter_control_keep_their_grades(self):
        rows = [dict(category="close", status="different", frames=10, checked=7,
                     reason="tick 7, peacock child 5 in move 131"),
                dict(category="throw", status="unsupported", frames=10, checked=8,
                     reason="tick 8, capture in s.HK_Loop"),
                dict(category="meter", status="unsupported", frames=10, checked=10,
                     reason="missing successful at-threshold control")]
        report = dict(self.doc, simulator_sha256="3"*64, cases=3, checked=25, matched_frames=0,
                      counts=dict(unsupported=2, different=1), results=rows)
        summary = measured_summary([report])
        self.assertIn("| Child requests | 1 | 1 | 0 |", summary)
        self.assertIn("| Special captures | 1 | 0 | 1 |", summary)
        self.assertIn("| Simultaneous strikes | 0 | 0 | 0 |", summary)
        self.assertIn("| Total | 2 | 1 | 1 |", summary)


if __name__ == "__main__":
    unittest.main()
