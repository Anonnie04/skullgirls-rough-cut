"""Keep legal Brass Knuckles evidence complete and require actual armor and recovery."""
from copy import deepcopy
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import bigband_armor as audit


def original(case):
    frames = [dict(move=21, p2_move=21, stop=0, p2_stop=0, y=0, p2_y=0, vy=0, p2_vy=0,
                   holding=0, p2_holding=0, life=15500, p2_life=15500, hits=0, p2_hits=0)
              for _ in case["frames"]]
    witness = [dict(armor=2, strength=1, life=15500) for _ in frames]
    for tick in range(40, 80):
        frames[tick]["move"] = 180
    for tick in range(42, len(frames)):
        frames[tick].update(life=15350, p2_hits=1)
        witness[tick].update(armor=1, life=15350)
    for tick in range(67, len(frames)):
        frames[tick].update(p2_life=14500, hits=1)
    return dict(frames=frames, witness=witness, reason=None)


class LegalBrassEvidenceTests(unittest.TestCase):
    def test_complete_input_matrix_has_no_prepared_state(self):
        trials = list(audit.cases())
        self.assertEqual(audit.runner.key(trials), "59de0656a8b49b4567ce8506120ab8bcff128b440ee712179f6dc6db74df3dc5")
        self.assertEqual(len(trials), 48)
        self.assertEqual(sum(len(c["frames"]) for c in trials), 14400)
        self.assertEqual(len({c["id"] for c in trials}), 48)
        groups = {}
        for c in trials:
            self.assertFalse(any(key in c for key in ("setup", "recovery_source", "source_move")))
            self.assertEqual(c["meter"], [0, 0])
            self.assertEqual(c["gap"], 95)
            actor = c["player"]-1
            frames = [row if not actor else row[::-1] for row in c["frames"]]
            if c["facing_right"] != (c["player"] == 1):
                frames = [[audit.mirror(a), audit.mirror(b)] for a, b in frames]
            self.assertEqual(frames[4:40], [[audit.D|audit.B, audit.LP if c["family"] == "jab" and tick == 36 else 0]
                                           for tick in range(4, 40)])
            button = {"light": audit.LP, "medium": audit.MP, "heavy": audit.HP}[c["strength"]]
            self.assertEqual(frames[40], [audit.F|button, 0])
            self.assertEqual(sum(bool(row[1]) for row in frames), int(c["family"] == "jab"))
            groups.setdefault((c["strength"], c["family"]), set()).add(
                (c["opponent"], c["player"], c["facing_right"]))
        self.assertEqual(len(groups), 6)
        self.assertTrue(all(len(matrix) == 8 for matrix in groups.values()))

    def test_equal_frames_without_absorption_and_recovery_earn_no_credit(self):
        c = next(c for c in audit.cases() if c["strength"] == "medium" and c["family"] == "jab")
        ref = original(c)
        self.assertTrue(audit.outcome(c, ref)["positive"])
        for key, value in (("armor", 2), ("life", 15500)):
            changed = deepcopy(ref)
            changed["witness"][42][key] = value
            self.assertFalse(audit.outcome(c, changed)["positive"])
        for key, value in (("move", 257), ("stop", 1)):
            changed = deepcopy(ref)
            changed["frames"][-1][key] = value
            self.assertFalse(audit.outcome(c, changed)["positive"])
        changed = deepcopy(ref)
        changed["witness"][40]["strength"] = 0
        self.assertFalse(audit.outcome(c, changed)["positive"])
        changed = deepcopy(ref)
        for frame in changed["frames"]:
            frame["hits"] = 0
        self.assertFalse(audit.outcome(c, changed)["positive"])
        self.assertFalse(audit.outcome(c, dict(ref, reason="stopped"))["positive"])

    def test_order_disagreement_or_missing_positive_outcome_stays_open(self):
        c = next(c for c in audit.cases() if c["strength"] == "medium" and c["family"] == "jab")
        key = c["id"]
        ref = original(c)
        played = {key: [{"tick": 0}]}
        with patch.object(audit.runner, "compare", return_value=dict(id=key, status="matched")):
            rows = audit.comparisons([c], {key: ref}, played, played, played)
            self.assertEqual(rows[0]["status"], "matched")
        with patch.object(audit.runner, "compare", return_value=dict(id=key, status="matched")):
            rows = audit.comparisons([c], {key: ref}, played, played, {key: [{"tick": 1}]})
            self.assertEqual(rows[0]["status"], "different")
        ref["frames"][-1]["move"] = 180
        with patch.object(audit.runner, "compare", return_value=dict(id=key, status="matched")):
            rows = audit.comparisons([c], {key: ref}, played, played, played)
            self.assertEqual(rows[0]["status"], "unreached")

    def test_reference_hashes_include_the_reused_native_pass(self):
        with patch.object(audit.runner, "dependencies", return_value={"engine": "fixed"}):
            hashes = audit.sources(SimpleNamespace(build=Path("unused")))
        self.assertEqual(hashes["engine"], "fixed")
        for name in ("bigband_armor.py", "bigband_armor_reference.py", "painwheel_armor_reference.py"):
            self.assertEqual(hashes[name], audit.runner.filia.digest(Path(audit.__file__).with_name(name)))


class TemporaryScopeTests(unittest.TestCase):
    def test_only_authored_brass_hit_records_use_the_native_temporary_pass(self):
        data = dict(flags=2, destroy=False, hit=None, clear_hit=False, spawns=[])
        point = SimpleNamespace(tables=SimpleNamespace(arguments=[None, None, "bigband"]),
                                current=180, move=dict(tick=dict(frame=data)),
                                apply_frame=lambda frame, variant=False: frame["flags"], animate=lambda: 0,
                                slot=lambda slot: 1 if slot == 6 else 2)
        oracle = SimpleNamespace(collision=SimpleNamespace(participants=lambda: (point,)))
        audit.armor.configure(oracle)
        oracle.collision.participants()
        with patch.object(audit.armor, "temporary_incoming") as execute:
            self.assertEqual(point.apply_frame(data, variant=True), 0)
            execute.assert_called_once_with(point)
            self.assertEqual(data["flags"], 2)
        point.current = 21
        with self.assertRaises(audit.runner.UnsupportedTransition):
            point.apply_frame(data, variant=True)


if __name__ == "__main__":
    unittest.main()
