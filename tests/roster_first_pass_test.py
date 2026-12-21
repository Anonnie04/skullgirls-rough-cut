"""Offline gates for the independent point-probe inventory."""
import json
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_first_pass as probe
from filia_inventory import mirror


def result(status="matched", **extra):
    row = dict(id="example", status=status, frames=2, checked=2, reference_moves=[5], observed_moves=[5],
               differing_fields={}, reason=None)
    row.update(extra)
    return row


class LedgerTests(unittest.TestCase):
    def test_equal_misses_preserve_action_grade(self):
        missed = result("unreached", outcome_error="no entry")
        control = result("unsupported", reason="missing successful at-threshold control")
        unsupported = result("unsupported", reason="unmeasured", checked=1)
        rollback = result("different", rollback={"tick": 1})
        cases = [(dict(id=str(i)), r) for i, r in enumerate((result(), missed, control, unsupported, rollback))]
        totals = probe.measurements(cases)
        self.assertEqual((totals["confirmed"], totals["equal"], totals["notes"]), (1, 3, 2))
        self.assertEqual((totals["open"], totals["equal_ticks"], totals["rollback"]), (2, 6, 1))
        self.assertEqual(missed["status"], "unreached")
        self.assertEqual(control["status"], "unsupported")

    def test_queue_preserves_failures_and_pending_only(self):
        pairs = [({"id": "a"}, result("different", first={"tick": 1})),
                 ({"id": "b"}, result("unreached", outcome_error="did not enter"))]
        trial = [{"id": key, "primary_target": 9} for key in "abc"]
        rows = list(probe.collect("parasoul", {"destinations": []}, pairs, trial, {}))
        self.assertEqual([(r["kind"], r["id"]) for r in rows if "id" in r],
                         [("recheck", "a"), ("run", "c")])
        self.assertEqual(rows[0]["first"]["tick"], 1)
        self.assertTrue(any(r.get("group") == "burst" for r in rows))

    def test_corner_changes_only_absolute_start_and_label(self):
        controls = []
        for opponent in ("parasoul", "filia"):
            for player in (1, 2):
                for right in (True, False):
                    ident = f"parasoul.vs-{opponent}.p{player}.s-hp.close.{'r' if right else 'l'}"
                    controls.append(dict(id=ident, gap=95, player=player, opponent=opponent,
                                         frames=[[0, 0]], category="close", facing_right=right, intent="hit"))
        trials = probe.corner_trials(controls)
        self.assertEqual(len(trials), 8)
        for case, trial in zip(controls, trials, strict=True):
            self.assertNotIn("x", case)
            p1 = trial.pop("x")
            p2 = p1 + (95 if case["facing_right"] else -95)
            actor, defender = (p1, p2) if case["player"] == 1 else (p2, p1)
            self.assertIn((actor, defender), ((3565, 3660), (185, 90)))
            self.assertEqual(dict(trial, id=case["id"], category="close"), case)
        with self.assertRaises(ValueError):
            probe.corner_trials(controls[:-1])

    def test_independent_reports_cannot_be_mixed_across_builds(self):
        with tempfile.TemporaryDirectory() as top:
            root = Path(top)
            fixture = dict(character="peacock", simulator_sha256="old", cases=8, checked=40,
                           counts={"matched": 4, "different": 4})
            probe.save_json(root / "tag/peacock.json", fixture)
            with self.assertRaises(ValueError):
                probe.independent("peacock", [], root, "new")
            evidence = probe.independent("peacock", [], root, "old")
            self.assertIn("4/8", evidence["tag"]["gaps"][0])
            self.assertNotIn("team", evidence)

    def test_reserve_notes_require_full_replay_and_preserve_original_grade(self):
        row = dict(status="unreached", unreached="no contact", id="miss", checked=3,
                   original_ticks=3, host_ticks=3)
        self.assertEqual(probe.reserve_notes([row]), ["miss"])
        self.assertEqual(row["status"], "unreached")
        for change in (dict(status="unsupported"), dict(status="different"), dict(reverse={}),
                       dict(first={}), dict(checked=2), dict(host_ticks=4), dict(reason="stopped"),
                       dict(original_ticks=0, host_ticks=0, checked=0)):
            self.assertEqual(probe.reserve_notes([dict(row, **change)]), [])
        with tempfile.TemporaryDirectory() as top:
            root = Path(top)
            fixture = dict(character="peacock", simulator_sha256="old", cases=1, checked=3,
                           counts={"unreached": 1}, results=[row], order_checked=True, restore_checked=True)
            probe.save_json(root / "reserve/peacock.json", fixture)
            evidence = probe.independent("peacock", [], root, "old")["reserve"]
            self.assertEqual(evidence["notes"], ["miss"])
            self.assertEqual(evidence["counts"], {"unreached": 1})
            self.assertEqual(evidence["gaps"], [])
            fixture["restore_checked"] = False
            probe.save_json(root / "reserve/peacock.json", fixture)
            with self.assertRaises(ValueError):
                probe.independent("peacock", [], root, "old")

    def test_projection_only_admits_a_registered_native_extension(self):
        old = {"reference_key": "earlier", "reference_hashes": {"core": "ok"}, "comparator_sha256": "same"}
        module = Path(probe.__file__).with_name("roster_point_projectile.py")
        changed = {**old["reference_hashes"], module.name: probe.digest(module)}
        key = hashlib.sha256(json.dumps(changed, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        extra = dict(old, reference_key=key, reference_hashes=changed)
        with self.assertRaises(ValueError):
            probe.validate_cohorts("peacock", old, extra, False)
        probe.validate_cohorts("peacock", old, extra, True)
        with self.assertRaises(ValueError):
            probe.validate_cohorts("eliza", old, extra, True)
        with self.assertRaises(ValueError):
            probe.validate_cohorts("peacock", old, dict(extra, comparator_sha256="different"), True)
        changed["core"] = "different"
        with self.assertRaises(ValueError):
            probe.validate_cohorts("peacock", old, extra, True)

    def test_slot_and_facing_matrix(self):
        # Construct the minimum input-reading link using a real button field.
        cond = dict(reject=None, steps=[dict(buttons=[0] + [10] * 14, directions=[9, 10, 10])])
        moves = [dict(index=0, name="s.WP", transitions=[dict(target=1, condition=cond)]),
                 dict(index=1, name="s.WP_2nd", transitions=[], frames=[dict(script=[])])]
        cases = probe.generate(dict(entity_name="parasoul", moves=moves))
        self.assertEqual(len({r["id"] for r in cases}), 8)
        self.assertEqual({c["opponent"] for c in cases}, {"filia", "parasoul"})
        for c in cases:
            self.assertEqual((c["source_move"], c["primary_target"], c["expected_move"]), (0, 1, 1))
            actor = c["player"] - 1
            self.assertEqual(c["frames"][4][actor], probe.LP)
            self.assertFalse(any(frame[1 - actor] for frame in c["frames"]))
        with self.assertRaises(ValueError):
            probe.generate(dict(entity_name="filia", moves=moves))


def check_saved(folder):
    """Inspect generated artifacts without an emulator or installed tables."""
    import importlib
    runner = importlib.import_module("compare-roster")
    rows = list(map(json.loads, (folder / "targets.jsonl").read_bytes().splitlines()))
    runner.validate(rows)
    corner_path = folder / "corners.jsonl"
    if corner_path.exists():
        corners = list(map(json.loads, corner_path.read_bytes().splitlines()))
        runner.validate(rows + corners)
        if len(corners) != 8 * len({r["character"] for r in rows}):
            raise ValueError("Incomplete standing HP corner controls")
        print(len(corners), "additional corner trials")
    groups = {}
    for row in rows:
        if row["opponent"] not in (row["character"], "filia"):
            raise ValueError(f"Unverified matchup {row['id']}")
        family = (row["character"], row["id"].split(".")[3], row["category"])
        groups.setdefault(family, []).append(row)
    for key, trials in groups.items():
        if len(trials) != 8 or len({(r["opponent"], r["player"], r["facing_right"]) for r in trials}) != 8:
            raise ValueError(f"Missing slot, side or opponent for {key}")
        for row in trials:
            right = row["facing_right"] == (row["player"] == 1)
            canonical = [[a, b] if row["player"] == 1 else [b, a] for a, b in row["frames"]]
            if not right:
                canonical = [[mirror(a), mirror(b)] for a, b in canonical]
            if canonical != trials[0]["frames"]:
                raise ValueError(f"Relative input mismatch for {row['id']}")
    print(len(groups), "independent probe families,", len(rows), "valid streams")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--generated":
        check_saved(Path(sys.argv[2]))
    else:
        unittest.main()
