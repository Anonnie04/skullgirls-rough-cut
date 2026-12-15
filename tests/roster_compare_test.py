"""Failures of the roster observer and outcome gates must survive aggregation."""
import importlib
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
runner = importlib.import_module("compare-roster")


class RosterComparison(unittest.TestCase):
    def setUp(self):
        self.case = dict(id="jab", character="parasoul", player=2, opponent="filia", gap=95,
                         category="close", intent="hit", expected_move=112, facing_right=False,
                         frames=[[0, 0], [0, 16], [0, 0]])
        self.frames = [dict(tick=i, move=20, p2_move=112 if i else 20, hits=0, blocked=0,
                            p2_hits=int(i == 2), p2_blocked=0, life=15500 if i < 2 else 15100,
                            p2_life=15500, p2_holding=0) for i in range(3)]

    def compare(self, **kwargs):
        return runner.compare(dict(self.case, **kwargs), self.frames, self.frames, self.frames, None)

    def test_slots(self):
        runner.validate([self.case])
        self.assertEqual(next(runner.serialize([self.case])).split()[:6],
                         ["jab", "filia", "0", "95", "parasoul", "3"])
        self.assertEqual(self.compare()["status"], "matched")
        self.assertEqual(self.compare(player=1)["status"], "unreached")

    def test_matchup_gate(self):
        with self.assertRaises(ValueError):
            runner.validate([dict(self.case, opponent="peacock")])

    def test_extensions_have_scoped_dependencies(self):
        hashes = lambda name: runner.extensions.hashes(name, lambda p: p.stat().st_size)
        self.assertFalse(hashes("filia"))
        self.assertIn("ext/roster_simultaneous.py", hashes("double"))
        self.assertIn("ext/roster_contacts.py", hashes("double"))
        self.assertIn("ext/roster_entities.py", hashes("valentine"))
        self.assertIn("ext/peacock_projectiles.py", hashes("peacock"))
        self.assertNotIn("ext/roster_projectiles.py", hashes("valentine"))
        self.assertNotIn("ext/roster_contacts.py", hashes("peacock"))

    def test_reference_cache_never_splices_a_prefix(self):
        # Store an empty native prefix with a known stop in the old bank.
        # Changing any ordinary dependency must still force a new replay.
        with TemporaryDirectory() as tmp:
            cache = Path(tmp)
            old = {"main": "v1", "roster_anchors.py": "v1"}
            new = dict(old, **{"ext/roster_extensions.py": "v2"})
            def lookup(c, sources=new, fresh=False):
                return runner.trace_path(c, sources, cache, fresh)

            for case, stop in (
                (self.case, "tick 0, parasoul child 33 in move 189"),
                (dict(self.case, character="msfortune"), "tick 0, msfortune child 14 in move 98"),
                (dict(self.case, character="double"), "tick 0, conditional or capture descriptor in move 146"),
                (dict(self.case, character="double", opponent="double", intent="trade",
                      category="trade", frames=[[runner.LP, runner.LP]]), "tick 0, simultaneous strikes"),
            ):
                prior = lookup(case, old, True)
                prior.parent.mkdir(exist_ok=True)
                prior.write_bytes(zlib.compress(runner.encode([[], stop])))
                want = lookup(case, fresh=True)
                self.assertNotEqual(want, prior)
                self.assertEqual(lookup(case), want)
                if case["intent"] != "trade":
                    prior.write_bytes(zlib.compress(runner.encode([[], "tick 0, unmodeled setup"])))
                    self.assertEqual(lookup(case), prior)
                    self.assertNotEqual(lookup(case, dict(new, main="v3")), prior)
                prior.write_bytes(zlib.compress(runner.encode([[{"tick": 0}], None])))
                with self.assertRaises(ValueError):
                    lookup(case)

    def test_two_identical_misses(self):
        self.frames[-1].update(p2_hits=0, life=15500)
        for intent in ("hit", "block", "tech", "throw", "trade"):
            self.assertEqual(self.compare(intent=intent)["status"], "unreached")
        self.assertEqual(self.compare(intent="miss")["status"], "matched")
        self.frames[-1]["p2_blocked"] = 1
        self.assertEqual(self.compare(intent="block")["status"], "matched")
        self.assertEqual(self.compare(intent="miss")["status"], "unreached")

    def test_capture(self):
        self.assertEqual(self.compare(intent="throw")["status"], "unreached")
        self.frames[1]["p2_holding"] = 1
        self.assertEqual(self.compare(intent="throw")["status"], "matched")
        self.assertEqual(self.compare(intent="tech")["status"], "unreached")
        self.frames[-1]["life"] = 15500
        self.assertEqual(self.compare(intent="tech")["status"], "matched")
        self.frames[-1]["p2_holding"] = 1
        self.assertEqual(self.compare(intent="tech")["status"], "unreached")

    def test_cancel_must_land_source_and_followup(self):
        self.assertEqual(self.compare(category="cancel", source_move=20)["status"], "unreached")
        self.frames[0]["p2_hits"] = self.frames[1]["p2_hits"] = 1
        self.assertEqual(self.compare(category="cancel", source_move=20)["status"], "unreached")
        self.frames[2]["p2_hits"] = 2
        self.assertEqual(self.compare(category="cancel", source_move=20)["status"], "matched")

    def test_escape_before_first_hit(self):
        self.frames[1].update(p2_holding=1, p2_move=148)
        self.frames[2].update(p2_hits=0, life=15500, p2_move=152)
        options = dict(category="throw", intent="tech", expected_move=152)
        self.assertEqual(self.compare(**options)["status"], "unreached")
        self.case["frames"][1][0] = runner.LP | runner.LK
        self.assertEqual(self.compare(**options)["status"], "matched")
        self.frames[1]["life"] -= 10
        self.assertEqual(self.compare(**options)["status"], "unreached")
        self.frames[1].update(life=15500, p2_move=152)
        self.assertEqual(self.compare(**options)["status"], "unreached")

    def test_rejection_requires_control(self):
        accepted = dict(self.case, intent="move", meter=[500, 100])
        rejected = dict(self.case, id="below", intent="reject", control_id="jab", meter=[500, 99])
        for control, expected in ((accepted, "matched"), (dict(accepted, gap=200), "unsupported")):
            results = [dict(status="matched"), dict(status="matched")]
            runner.check_controls([control, rejected], results)
            self.assertEqual(results[1]["status"], expected)

    def test_rollback_failure_and_prefix(self):
        restored = [*self.frames[:2], dict(self.frames[-1], checksum=8)]
        self.frames[-1]["checksum"] = 7
        result = runner.compare(self.case, self.frames, restored, self.frames, None)
        self.assertEqual(result["status"], "different")
        self.assertEqual(result["rollback"]["tick"], 2)
        expected = [self.frames[0], dict(self.frames[1], move=42)]
        result = runner.compare(self.case, self.frames, self.frames, expected, "unsupported helper")
        self.assertEqual(result["status"], "different")
        self.assertEqual(result["first"]["tick"], 1)
        result = runner.compare(self.case, self.frames, self.frames, self.frames[:2], "unsupported")
        self.assertEqual(result["status"], "unsupported")

    def test_gain_needs_matching_control(self):
        control = dict(self.case, intent="move", meter=[500, 100])
        for intent in ("move", "reject"):
            probe = dict(control, id="lower", intent=intent, control_id="jab", control_meter=100,
                         meter=[500, 98])
            for actual, expected in (("matched", "matched"), ("different", "unsupported")):
                results = [dict(status=actual), dict(status="matched")]
                runner.check_controls([control, probe], results)
                self.assertEqual(results[1]["status"], expected)


if __name__ == "__main__":
    unittest.main()
