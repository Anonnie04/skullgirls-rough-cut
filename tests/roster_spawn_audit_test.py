"""Offline acceptance and failure cases for the child-request delta audit."""

from collections import Counter
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_spawn_audit as audit


class SpawnAuditTests(unittest.TestCase):
    def setUp(self):
        self.before = dict(reason="tick 1, parasoul child 33 in move 189", status="unsupported",
                           reference_bank="a" * 64, checked=1, frames=3)
        self.first = [{"tick": 0, "x": 1, "p2_pose": 3}]
        self.longer = self.first + [{"tick": 1, "x": 2, "p2_pose": 3}]
        self.full = self.longer + [{"tick": 2, "x": 2, "p2_pose": 3}]
        self.inputs = dict(id="row", character="parasoul", frames=[[0, 0]] * 3)

    def test_stop_families(self):
        for slug, reason, expected in (
            ("parasoul", self.before["reason"], (33, "direct")),
            ("annie", "tick 42, annie post-contact child 35 in move 207", (35, "post-contact")),
            ("parasoul", "tick 170, live tear contact requires child 66", (66, "tear contact")),
            ("peacock", "tick 412, nested item child 39", (39, "nested item")),
            ("marie", "tick 28, unbound child 6", (6, "other child")),
            ("marie", "tick 28, child allocation bound", None),
            ("marie", "tick 28, capture in move 1", None),
            ("marie", None, None),
        ):
            self.assertEqual(audit.request(slug, reason), expected)
        with self.assertRaises(ValueError):
            audit.request("filia", self.before["reason"])

    def test_change_of_reason_alone_is_not_measured_progress(self):
        other = dict(self.before, reason="tick 1, live tear contact requires child 66")
        self.assertEqual(audit.progress("parasoul", self.before, self.before, self.first, self.first), "Same stop")
        self.assertEqual(audit.progress("parasoul", self.before, other, self.first, self.first), "Changed stop")

    def test_later_child_and_other_limit_are_distinct(self):
        for reason, kind in (("tick 2, live tear contact requires child 66", "Later child"),
                             ("tick 2, unmodeled contact predicate", "Later other")):
            new = dict(self.before, reason=reason, checked=2)
            self.assertEqual(audit.progress("parasoul", self.before, new, self.first, self.longer), kind)

    def test_complete_does_not_require_a_match(self):
        for grade, reason in (("matched", None), ("different", None),
                              ("unreached", None), ("unsupported", audit.CONTROL)):
            new = dict(self.before, status=grade, reason=reason, checked=3)
            self.assertEqual(audit.progress("parasoul", self.before, new, self.first, self.full), "Complete")

    def test_changed_second_point_or_shortened_trace_fails(self):
        for later in ([], [dict(self.first[0], p2_pose=5)]):
            issues = []
            self.assertEqual(audit.compare("parasoul", self.before, self.before, self.first, later, issues),
                             "Invalid")
            self.assertTrue(issues)

    def test_prior_mismatch_is_retained(self):
        original = dict(self.before, status="different", first={"tick": 0})
        complete = dict(original, reason=None, checked=3)
        self.assertEqual(audit.compare("parasoul", original, complete, self.first, self.full, []), "Complete")
        for new in (dict(complete, first={"tick": 1}), dict(complete, status="matched", first=None)):
            issues = []
            self.assertEqual(audit.compare("parasoul", original, new, self.first, self.full, issues), "Invalid")
            self.assertTrue(issues)

    def test_new_mismatch_must_follow_the_prefix(self):
        for tick, expected in ((0, "Invalid"), (1, "Complete")):
            new = dict(self.before, status="different", first={"tick": tick}, reason=None, checked=3)
            self.assertEqual(audit.compare("parasoul", self.before, new, self.first, self.full, []), expected)

    def test_short_match_never_counts(self):
        short = dict(self.before, status="matched", checked=2, reason=None)
        issues = []
        self.assertEqual(audit.compare("parasoul", self.before, short, self.first, self.longer, issues), "Invalid")
        self.assertTrue(issues)

    def test_host_and_native_pins(self):
        report = dict(simulator_sha256=audit.HOST, reference_hashes=audit.SOURCES,
                      reference_key=audit.runner.key(audit.SOURCES), comparator_sha256="e" * 64)
        audit.check_pin(report, audit.HOST)
        for change in (dict(simulator_sha256=audit.HOST[:8] + "0" * 56),
                       dict(reference_key="0" * 64), dict(reference_hashes={})):
            with self.assertRaises(ValueError):
                audit.check_pin(dict(report, **change), audit.HOST)

    def test_stale_dependencies_and_comparator(self):
        report = dict(comparator_sha256="a", reference_hashes={"old.py": "c"})
        self.assertFalse(audit.freshness(report, {"old.py": "c"}, "a"))
        self.assertEqual(len(audit.freshness(report, {"old.py": "d", "new.py": "e"}, "b")), 2)

    def test_smaller_pinned_cohort_and_filtered_output(self):
        # A future baseline can have a different number of stops.
        old = dict(self.before, id="row")
        new = dict(old, reason=None, status="matched", reference_bank="b" * 64, checked=3)
        pin = audit.runner.key([audit.cohort(self.inputs, old)])
        sample = audit.SpawnAudit(baseline=pin)
        metadata = dict(comparator_sha256="f", fast=True)
        before = metadata, {"row": (self.inputs, old), "unrelated": ({}, {"reason": None})}
        after = metadata, {"row": (self.inputs, new)}
        with (patch.object(audit, "load", side_effect=[before, after]),
              patch.object(audit.runner, "dependencies", return_value={}),
              patch.object(audit, "freshness", return_value=[]),
              patch.object(audit, "selected_bank", return_value=new["reference_bank"]),
              patch.object(audit, "original", side_effect=[self.first, self.full])):
            sample.add(Path("before"), Path("after"), "parasoul", (None, None), Path("build"))
        sample.validate()
        self.assertEqual(sample.groups["parasoul", (33, "direct")]["Complete"], 1)
        self.assertEqual(sample.stats["measured"], 1)
        self.assertEqual(sample.stats["extra"], 2)
        self.assertEqual(sample.transitions, Counter({("unsupported", "matched"): 1}))
        sample.inputs[0] = audit.cohort(dict(self.inputs, frames=[[2, 2]] * 3), old)
        with self.assertRaises(ValueError):
            sample.validate()


if __name__ == "__main__":
    unittest.main()
