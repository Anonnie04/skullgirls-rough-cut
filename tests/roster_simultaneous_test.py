"""Mirror trade fixture tests. Optionally audit the 17 comparison reports."""

import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_inventory import D, LP, LK
from filia_reference import UnsupportedTransition
import roster_simultaneous as sim
from roster_status import read_report

runner = importlib.import_module("compare-roster")


class Simultaneous(unittest.TestCase):
    def setUp(self):
        self.case = dict(character="parasoul", opponent="parasoul", expected_move=112,
                         intent="trade", category="trade", frames=[[0, 0], [LP, LP], [0, 0]])

    def test_scope(self):
        self.assertTrue(sim.affects(self.case))
        self.assertTrue(sim.affects(dict(self.case, frames=[[D | LK, D | LK]])))
        for changes in (dict(opponent="filia"), dict(intent="hit"), dict(category="close"),
                        dict(requires=["projectile"]), dict(frames=[[0, 0]]), dict(frames=[[LP, 0]]),
                        dict(frames=[[LP, LP], [LP, LP]]), dict(frames=[[LP, LP], [D, D]])):
            with self.subTest(changes=changes):
                self.assertFalse(sim.affects(dict(self.case, **changes)))

    def test_non_trade_uses_existing_replay(self):
        previous = Mock(return_value=iter([{"tick": 0}]))
        oracle = SimpleNamespace(run_case=previous)
        sim.configure(oracle)
        case = dict(self.case, category="whiff", intent="miss")
        self.assertEqual(list(oracle.run_case(case)), [{"tick": 0}])
        previous.assert_called_once_with(case)

    def test_order_agreement(self):
        trial = (["startup"], [{"tick": 0}, {"tick": 1}])
        with patch.object(sim, "_trial", return_value=trial) as run:
            rows = list(sim._paired(None, None, self.case))
        self.assertEqual(rows, trial[1])
        self.assertEqual([c.args[-1] for c in run.call_args_list], [(0, 1), (1, 0)])

    def test_order_sensitive_recovery_is_unsupported(self):
        a = (["startup"], [{"tick": 0}, {"tick": 1, "life": 5}])
        b = (["startup"], [{"tick": 0}, {"tick": 1, "life": 4}])
        with patch.object(sim, "_trial", side_effect=[a, b]):
            stream = sim._paired(None, None, self.case)
            self.assertEqual(next(stream), {"tick": 0})
            with self.assertRaisesRegex(UnsupportedTransition, "tick 1, .*contact order"):
                next(stream)

    def test_order_sensitive_startup_is_unsupported(self):
        with patch.object(sim, "_trial", side_effect=[([1], []), ([2], [])]):
            with self.assertRaisesRegex(UnsupportedTransition, "startup changed"):
                list(sim._paired(None, None, self.case))

    def test_recovery_requires_real_return_through_stand(self):
        point = SimpleNamespace(current=22, support=True, hit=None, slot=lambda _: 0,
                                move={"name": "Stand_Loop"},
                                tables=SimpleNamespace(stand=21, moves={21: {"successor": 22}}))
        rows = [{"move": 21, "p2_move": 22}, {"move": 22, "p2_move": 22}]
        self.assertTrue(sim._recovered(point, "", rows))
        self.assertFalse(sim._recovered(point, "p2_", rows))
        for changes in (dict(hit=True), dict(slot=lambda i: i == 0x34), dict(slot=lambda i: i == 0x35),
                        dict(current=23), dict(support=False), dict(move={"name": "WalkBack"})):
            self.assertFalse(sim._recovered(SimpleNamespace(**(vars(point) | changes)), "", rows))

    def test_contact_preparation_is_restored_on_failure(self):
        participants = Mock()
        collision = SimpleNamespace(participants=participants)
        with patch("roster_trades.incoming", side_effect=UnsupportedTransition("rejected")):
            with self.assertRaisesRegex(UnsupportedTransition, "rejected"):
                sim._trial(None, collision, self.case, (0, 1))
        self.assertIs(collision.participants, participants)

    def test_recovery_preserves_absolute_point_clock_order(self):
        events = []
        def actor(index):
            return SimpleNamespace(holding=None, ball=None, spike=None, actor=index, x=index, threat=False,
                                   set=lambda *_: None, viewport=Mock(), slot=lambda _: index == 0,
                                   advance=lambda _: events.append(("advance", index)), eligible=lambda: False)
        pair = [actor(0), actor(1)]
        scene = SimpleNamespace(cpu=SimpleNamespace(mem_read=lambda *_: b"\0"),
                                freeze=lambda p, _: events.append(("freeze", p.actor)),
                                push_force=lambda p, _: events.append(("push", p.actor)),
                                tick_stun=lambda p: events.append(("stun", p.actor)),
                                separate=lambda *_: events.append(("separate",)))
        sim._recover(scene, pair, [0, 0])
        self.assertEqual(events, [("freeze", 0), ("advance", 1), ("push", 1),
                                  ("stun", 0), ("stun", 1), ("separate",)])
        pair[1].eligible = lambda: True
        with self.assertRaisesRegex(UnsupportedTransition, "additional active"):
            sim._recover(scene, pair, [0, 0])
        with self.assertRaisesRegex(UnsupportedTransition, "non-neutral"):
            sim._recover(scene, pair, [0, LP])

    def test_legacy_impact_prefix_cannot_supply_recovery(self):
        with TemporaryDirectory() as temp:
            folder = Path(temp)
            prior = folder / "old.z"
            prior.touch()
            src = {"ext/roster_extensions.py": "enabled", "ext/roster_simultaneous.py": "digest"}
            legacy = lambda _: prior
            read = lambda _: ([], "tick 9, simultaneous strikes")
            self.assertIsNone(runner.extensions.prior_trace(self.case, src, legacy, read))
            self.assertEqual(runner.extensions.prior_trace(
                dict(self.case, intent="move", category="movement"), src, legacy, read), prior)


def audit(folder, cache):
    """Check the original bank independently of the host summaries."""
    counts = Counter()
    for name in sim.CHARACTERS:
        cases = list(map(json.loads, (folder / name / "inputs.jsonl").read_bytes().splitlines()))
        report = read_report(folder, name, cases)
        physical = {}
        seen = set()
        for case, result in zip(cases, report["results"], strict=True):
            if case["intent"] != "trade":
                continue
            ident = case["id"]
            if not sim.affects(case) or result["status"] != "matched":
                raise ValueError(f"{ident} did not match")
            path = cache / result["reference_bank"] / (runner.key(case) + ".z")
            frames, reason = runner.read_trace(path)
            if reason or len(frames) != len(case["frames"]) or runner.outcome(case, frames):
                raise ValueError(f"{ident} incomplete original")
            key = (case["expected_move"], case["facing_right"])
            if physical.setdefault(key, frames) != frames:
                raise ValueError(f"{ident} physical stream changed with player label")
            seen.add((*key, case["player"]))
            impact = next((i for i, f in enumerate(frames) if f["hits"] or f["p2_hits"]), None)
            if not impact:
                raise ValueError(f"{ident} missing simultaneous damage")
            for side in ("", "p2_"):
                before, hit = frames[impact - 1], frames[impact]
                if (before[side + "move"] != case["expected_move"] or not hit[side + "stop"] or
                        hit[side + "life"] >= before[side + "life"] or
                        not any(f[side + "move"] == frames[0][side + "move"] for f in frames[impact + 1:])):
                    raise ValueError(f"{ident} missing attack, damage, stop or recovery")
                for i, f in enumerate(frames):
                    if (f[side + "hits"] != int(i >= impact) or f[side + "blocked"] or
                            f[side + "holding"] or i >= impact and f[side + "life"] != hit[side + "life"]):
                        raise ValueError(f"{ident} unexpected contact at {i}")
            counts.update(cases=1, frames=len(frames), through_impact=impact + 1)
        moves = {k[0] for k in physical}
        if len(moves) != 2 or seen != {(m, f, p) for m in moves for f in (True, False) for p in (1, 2)}:
            raise ValueError(f"{name} missing orientation or player assignment")
    if counts["cases"] != 8 * len(sim.CHARACTERS):
        raise ValueError("Unexpected mirror inventory")
    print(dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reports", type=Path, help="Also inspect all 17 generated reports")
    parser.add_argument("--cache", type=Path, default=runner.ROOT / "build/.roster-reference")
    args, rest = parser.parse_known_args()
    if args.reports:
        audit(args.reports, args.cache)
    unittest.main(argv=[sys.argv[0], *rest])
