"""Offline checks for W31 identity, grade changes and isolated point-release exceptions."""

from argparse import Namespace
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import json
import re
import sys
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_combat_delta as gate

runner = gate.runner
BASE = "a"*64
FRESH = "b"*64


def case(ident="parasoul.vs-filia.p1.sample.close.r", **overrides):
    obj = dict(id=ident, character="parasoul", opponent="filia", player=1, facing_right=True,
               frames=[[0, 0], [4, 0], [0, 0]], category="close", expected_move=20, intent="move",
               meter=[100, 500], gap=100)
    obj.update(overrides)
    return obj


def sample(c):
    frame = dict.fromkeys(runner.REQUIRED, 0)
    return [dict(frame, tick=i, move=20, p2_move=20, life=15500, p2_life=15500) for i in range(len(c["frames"]))]


def compare(c, original, tick=None, *, field="x", reason=None):
    actual = sample(c)
    if tick is not None:
        actual[tick][field] = 2
    return dict(runner.compare(c, actual, actual, original, reason), reference_bank=BASE)


def write(cache, c, rows, *, bank=BASE, level=2, reason=None):
    dst = cache / bank / (runner.key(c)+".z")
    dst.parent.mkdir(exist_ok=True, parents=True)
    dst.write_bytes(zlib.compress(runner.encode([rows, reason]), level=level))


class InventoryTests(unittest.TestCase):
    def test_whole_roster_and_independent_pins(self):
        self.assertEqual(set(gate.PINS), set(gate.CHARACTERS))
        self.assertEqual((gate.TOTAL, gate.TOTAL-gate.COUNTS["matched"]), (19544, 3367))
        self.assertEqual(len({d for row in gate.PINS.values() for d in row}), 34)
        report = dict(inputs_sha256=BASE, simulator_sha256=gate.HOST, reference_key=FRESH,
                      comparator_sha256=gate.COMPARATOR, compared_fields=["x"], fast=True, results=[])
        for name in report:
            self.assertNotEqual(gate.inventory_hash(report), gate.inventory_hash({**report, name: None}))

    def test_scope_closes_over_controls_without_reordering(self):
        prior = {
            "pass": (case("pass"), dict(status="matched")),
            "other": (case("other"), dict(status="different")),
            "missing": (case("missing", control_id="pass", category="meter"), dict(status="unsupported")),
            "miss": (case("miss"), dict(status="unreached")),
        }
        primary, rows = gate.targets(prior, "open", re.compile("."))
        self.assertEqual(primary, {"other", "missing", "miss"})
        self.assertEqual(list(rows), list(prior))
        primary, rows = gate.targets(prior, "unsupported", re.compile("missing"), ["meter"])
        self.assertEqual(primary, {"missing"})
        self.assertEqual(list(rows), ["pass", "missing"])
        del prior["pass"]
        with self.assertRaisesRegex(ValueError, "control"):
            gate.targets(prior, "open", re.compile("."))

    def test_filters_do_not_authorize_relabeling_or_foreign_inputs(self):
        pairs = {i: (case(i), {}) for i in ["one", "two"]}
        for invalid in ({"one": pairs["one"]}, dict(reversed(list(pairs.items()))),
                        dict(pairs, extra=(case("extra"), {})),
                        dict(pairs, two=(case("two", expected_move=21), {})),
                        dict(pairs, one=(case("one", frames=[[0, 0]]), {}))):
            with self.assertRaises(ValueError):
                gate.check_inputs(pairs, pairs, invalid)
        with self.assertRaises(ValueError):
            runner.validate([case(opponent="peacock")])

    def test_only_registered_dependency_is_allowed(self):
        hashes = {"game": BASE}
        before = dict(reference_hashes=hashes, reference_key=runner.key(hashes),
                      compared_fields=["move"], comparator_sha256=BASE, fast=True)
        gate.verify_reports(before, before, hashes, BASE, False)
        for bad in (dict(before, compared_fields=[]), dict(before, fast=False),
                    dict(before, comparator_sha256=FRESH), dict(before, reference_key=BASE)):
            with self.assertRaises(ValueError):
                gate.verify_reports(before, bad, hashes, BASE, False)
        for source in (gate.POINT_SOURCE, "d"*64):
            current = dict(hashes, **{"roster_point_release.py": source})
            fresh = dict(before, reference_hashes=current, reference_key=runner.key(current))
            with self.assertRaises(ValueError):
                gate.verify_reports(before, fresh, current, BASE, False)
            if source == gate.POINT_SOURCE:
                gate.verify_reports(before, fresh, current, BASE, True)
            else:
                with self.assertRaises(ValueError):
                    gate.verify_reports(before, fresh, current, BASE, True)


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.cache = Path(work.name)
        self.c = case()
        self.rows = sample(self.c)
        write(self.cache, self.c, self.rows)
        self.matched = compare(self.c, self.rows)

    def problems(self, old, new, allow_release=False):
        return gate.verify_row(self.c, old, new, (self.cache, self.cache), FRESH, allow_release)[0]

    def test_uncompressed_trace_pin_survives_recompression_only(self):
        rows = {"one": (self.c, self.matched)}
        pin = gate.originals_hash(self.cache, rows)
        write(self.cache, self.c, self.rows, level=9)
        self.assertEqual(pin, gate.originals_hash(self.cache, rows))
        self.rows[2]["p2_x"] = 3
        write(self.cache, self.c, self.rows)
        self.assertNotEqual(pin, gate.originals_hash(self.cache, rows))

    def test_fresh_bank_must_reproduce_every_tick_and_stop(self):
        revised = dict(self.matched, reference_bank=FRESH)
        write(self.cache, self.c, self.rows, bank=FRESH, level=9)
        self.assertFalse(self.problems(self.matched, revised))
        write(self.cache, self.c, self.rows, bank=FRESH, reason="different stop")
        self.assertIn("Original trace or stop changed", self.problems(self.matched, revised))
        self.rows[2]["p2_pose"] += 1
        write(self.cache, self.c, self.rows, bank=FRESH)
        self.assertIn("Original trace or stop changed", self.problems(self.matched, revised))
        write(self.cache, self.c, self.rows, bank="c"*64)
        errors = self.problems(self.matched, dict(revised, reference_bank="c"*64))
        self.assertIn("Unexpected or stale original bank", errors)

    def test_earlier_first_difference_lost_pass_and_rollback(self):
        early = compare(self.c, self.rows, 0)
        late = compare(self.c, self.rows, 2)
        self.assertFalse(self.problems(early, late))
        self.assertFalse(self.problems(early, self.matched))
        self.assertIn("Mismatch on a previously equal tick", self.problems(late, early))
        self.assertIn("Lost pass", self.problems(self.matched, early))
        self.assertIn("Rollback divergence", self.problems(early, dict(late, rollback={"tick": 1})))
        self.assertIn("Unapproved extension of a previous original",
                      self.problems(dict(early, checked=2), self.matched))

    def test_forged_first_difference_and_outcomes_do_not_pass(self):
        early = compare(self.c, self.rows, 0)
        late = compare(self.c, self.rows, 2)
        late["first"]["differences"]["x"][1] += 1
        self.assertTrue(any("divergent fields" in e for e in self.problems(early, late)))
        for update in (dict(status="unreached"), dict(outcome_error="did not enter 20"), dict(hits=1),
                       dict(reference_moves=[19]), dict(reason="stop"), dict(observed_moves=[19])):
            self.assertTrue(self.problems(early, dict(self.matched, **update)))

    def test_actual_miss_or_stop_remains_open_after_divergence_clears(self):
        for target, reason, status in ((19, None, "unreached"), (20, "tick 2, incomplete", "unsupported")):
            self.c = case(expected_move=target)
            raw = self.rows[:2] if reason else self.rows
            write(self.cache, self.c, raw, reason=reason)
            old = compare(self.c, raw, 1, reason=reason)
            new = compare(self.c, raw, reason=reason)
            self.assertEqual(new["status"], status)
            self.assertEqual(gate.change_kind(old, new), "Exposed "+status)
            self.assertFalse(self.problems(old, new))
            self.assertTrue(self.problems(old, dict(new, status="matched")))

    def test_same_tick_fields_and_values_retained_in_json(self):
        args = Namespace(build=Path(), details=True, before=Path("old"), after=Path("new"))
        with patch.object(runner.filia, "digest", return_value=FRESH):
            audit = gate.Audit(args)
        old, new = (compare(self.c, self.rows, 2, field=k) for k in ("x", "y"))
        self.assertEqual(gate.change_kind(old, new), "Same tick, fields changed")
        audit.record(self.c, old, new, True, [])
        change = json.loads(audit.details[0])
        self.assertEqual(change["before_first"]["fields"], {"x": [0, 2]})
        self.assertEqual(change["after_first"]["fields"], {"y": [0, 2]})
        self.assertIn("Same tick, fields changed", audit.render())
        old["first"]["differences"]["x"][1] = 3
        self.assertEqual(gate.change_kind(old, compare(self.c, self.rows, 2)), "Same tick, values changed")


class PointReleaseTests(unittest.TestCase):
    def test_entire_reviewed_set_and_immutable_controls(self):
        self.assertEqual(Counter(k.split(".")[0] for k in gate.POINT_ROWS),
                         Counter(peacock=16, painwheel=32, marie=16, valentine=8))
        for ident, (tick, stop, _) in gate.POINT_ROWS.items():
            slug, _, port, *_ = ident.split(".")
            player = int(port[-1])
            c = case(ident, character=slug, player=player, intent="throw", frames=[[0, 0]] * (tick+stop+3))
            owner, victim = ("", "p2_") if player == 1 else ("p2_", "")
            timer = victim+"stop"
            prior = [{"tick": i, owner+"holding": int(i < tick), timer: max(0, stop+tick-i)}
                     for i in range(len(c["frames"]))]
            if slug == "valentine":
                prior[tick+1][timer] = 9 if player == 1 else 10
            rows = [dict(row) for row in prior]
            for i in range(1 if slug == "valentine" else stop):
                rows[tick+i][timer] -= 1
            with self.subTest(ident=ident), patch.dict(gate.POINT_ROWS, {ident: (tick, stop, runner.key(rows))}):
                def problem():
                    return gate.release_check(c, prior, rows)
                self.assertIsNone(problem())
                rows[tick-1][timer] += 1
                self.assertIn("earlier", problem())
                rows[tick-1][timer] -= 1
                rows[tick][timer] += 1
                self.assertIn("timer", problem())
                rows[tick][timer] -= 1
                rows[tick+1][timer] += 1
                self.assertIsNotNone(problem())
                rows[tick+1][timer] -= 1
                rows[-1]["other"] = 1
                self.assertIsNotNone(problem())
                self.assertIn("Unexpected", gate.release_check(dict(c, id="other"), prior, rows))

    def test_controls_require_fresh_key_and_unchanged_original(self):
        with TemporaryDirectory() as folder:
            cache = Path(folder)
            for category, holding in (("throw", 0), ("super", 1)):
                c = case(character="marie", category=category)
                rows = sample(c)
                rows[0]["holding"] = holding
                write(cache, c, rows)
                old = compare(c, rows)
                fresh = dict(old, reference_bank=FRESH)
                def verify(new):
                    return gate.verify_row(c, old, new, (cache, cache), FRESH, True)
                self.assertTrue(verify(old)[0])
                write(cache, c, rows, bank=FRESH)
                self.assertEqual(verify(fresh), ([], True, False))
                rows[1]["p2_stop"] = 2
                write(cache, c, rows, bank=FRESH)
                self.assertIn("Original trace or stop changed", verify(fresh)[0])

    def test_release_is_opt_in_and_does_not_relax_host_checks(self):
        ident = "peacock.vs-filia.p1.forward-grab.throw.r"
        c = case(ident, character="peacock", intent="throw", category="throw")
        old = dict(status="different", checked=3, reference_bank=BASE, observed_moves=[20], reference_moves=[20])
        fresh = dict(old, reference_bank=FRESH, rollback={"tick": 2})
        original = sample(c)
        original[0]["holding"] = 1
        original[1]["p2_stop"] = 1
        revised = [dict(row, p2_stop=0) for row in original]
        with TemporaryDirectory() as folder, patch.object(gate, "original", return_value=revised), \
             patch.dict(gate.POINT_ROWS, {ident: (1, 1, runner.key(revised))}):
            cache = Path(folder)
            write(cache, c, original)
            write(cache, c, revised, bank=FRESH)
            denied, _, _ = gate.verify_row(c, old, fresh, (cache, cache), FRESH)
            self.assertIn("Original trace or stop changed", denied)
            enabled, probe, approved = gate.verify_row(c, old, fresh, (cache, cache), FRESH, True)
            self.assertEqual(enabled, ["Rollback divergence"])
            self.assertTrue(probe and approved)


if __name__ == "__main__":
    unittest.main()
