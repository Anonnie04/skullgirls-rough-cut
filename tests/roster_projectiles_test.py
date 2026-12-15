"""Paired projectile checks using the original only, with no host trace inputs."""

from importlib import import_module
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from filia_original import options
from filia_reference import UnsupportedTransition
from roster_fast import FastRosterReference
from roster_reference import RosterReference
import roster_extensions
import roster_projectiles


def case(character, keys, *, side=1, right=True, gap=780, opponent="filia", guard=0):
    pairs = [(key, guard) if side == 1 else (guard, key) for key in keys]
    origin = 1500 if right else 2250
    if side == 2:
        origin += gap if right else -gap
    return dict(character=character, player=side, opponent=opponent, gap=gap,
                facing_right=right if side == 1 else not right, x=origin, frames=pairs)


class Routing(unittest.TestCase):
    def test_only_exact_previous_stops(self):
        for name, child, move in (("peacock", 8, 140), ("peacock", 22, 167),
                                  ("parasoul", 33, 189), ("parasoul", 60, 224),
                                  ("parasoul", 32, 210), ("parasoul", 32, 211), ("parasoul", 32, 212)):
            probe = dict(character=name)
            reason = f"tick 18, {name} child {child} in move {move}"
            self.assertTrue(roster_projectiles.affects(probe, [], reason))
            for stop in (None, reason + "0", "tick 18, simultaneous strikes",
                         f"tick 18, {name} child 66 in move {move}"):
                self.assertFalse(roster_projectiles.affects(probe, [], stop))
            self.assertFalse(roster_projectiles.affects(dict(character="filia"), [], reason))


class Projectiles(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def oracle(cls, backend):
        args = cls.args
        engine = backend(args.exe, args.dump, args.data, args.modules)
        import_module("compare-roster").configure(engine)
        roster_extensions.configure(engine)
        return engine

    @classmethod
    def setUpClass(cls):
        cls.engine = cls.oracle(FastRosterReference)

    def trace(self, trial, engine=None):
        engine = engine or self.engine
        events = {}

        def observe(tick, side, objects):
            self.assertEqual(side, trial["player"] - 1)
            events[tick] = objects

        roster_projectiles.configure(engine, observe=observe)
        frames = list(engine.run_case(trial))
        self.assertEqual([f["tick"] for f in frames], list(range(len(trial["frames"]))))
        return frames, events

    def test_toss_inherits_absolute_inputs_and_sets_a_new_tear(self):
        for side in (1, 2):
            for right in (False, True):
                back = 1 if right else 2
                sign = 1 if right else -1
                origin = 1500 if right else 2250
                prefix = "" if side == 1 else "p2_"
                command = [0] * 4 + [4, 4 | back, 256 | back]
                for hold in (1, 23):
                    with self.subTest(side=side, right=right, hold=hold):
                        keys = command + [256] * (hold - 1) + [0] * (55 - hold)
                        rows, events = self.trace(case("parasoul", keys, side=side, right=right, gap=400))
                        self.assertEqual(min(events), 18)
                        launch, = events[18]
                        self.assertEqual((launch["child"], launch["x"], launch["y"], launch["vy"]),
                                         (33, origin + sign * 91, 169, 39))
                        self.assertEqual(rows[18][prefix + "x"], origin - sign * 29)
                        tick = 30 if hold == 23 else 54
                        self.assertEqual(events[tick - 1][0]["child"], 33)
                        settled, = events[tick]
                        self.assertEqual((settled["child"], settled["y"]), (34, 506 if hold == 23 else 542))
                        self.assertEqual(rows[-1][prefix + "hits"], 0)

    def test_napalm_shot_diagonal_and_live_callback_boundary(self):
        def shot(button):
            keys = [0] * 4 + [1] * 36 + [2 | button] + [0] * 155
            trial = case("parasoul", keys)
            del trial["x"]  # Use the roster's centered start at gap 780.
            return trial

        rows, events = self.trace(shot(32))
        self.assertEqual(rows[40]["move"], 211)
        self.assertEqual(min(events), 56)
        launch, = events[56]
        self.assertEqual((launch["child"], launch["x"], launch["y"]), (32, 1377, 130))
        self.assertEqual((events[57][0]["move"], events[57][0]["damage"]), (6, 375))
        self.assertEqual([(events[t][0]["y"], events[t][0]["vy"]) for t in (61, 62)],
                         [(30, -24), (54, 24)])
        self.assertEqual(events[98][0]["exit"], 1)
        self.assertEqual(events[99], [])
        self.assertEqual((rows[-1]["hits"], rows[-1]["blocked"]), (0, 0))
        for button, move, tick in ((16, 210, 87), (64, 212, 76)):
            with self.subTest(move=move):
                prefix = []
                with self.assertRaisesRegex(UnsupportedTransition,
                                            f"tick {tick}, live tear contact requires child 66"):
                    prefix.extend(self.engine.run_case(shot(button)))
                self.assertEqual(len(prefix), tick)
                self.assertEqual(prefix[40]["move"], move)

    def test_jump_kick_hit_guard_and_miss(self):
        keys = [0] * 4 + [8] * 4 + [0] * 4 + [256] + [0] * 48
        for side in (1, 2):
            for right in (False, True):
                source, target = ("", "p2_") if side == 1 else ("p2_", "")
                for block in (False, True):
                    with self.subTest(side=side, right=right, block=block):
                        guard = (6 if right else 5) if block else 0
                        rows, events = self.trace(case("peacock", keys, side=side, right=right, gap=180, guard=guard))
                        self.assertEqual(events[24][0]["child"], 8)
                        self.assertEqual(events[24][0]["y"], 237)
                        self.assertFalse(events[33][0]["resolved"])
                        self.assertTrue(events[34][0]["resolved"])
                        self.assertEqual(rows[34][target + "stop"], 9)
                        self.assertEqual(rows[34][target + "life"], 15500 if block else 15000)
                        self.assertEqual((rows[-1][source + "hits"], rows[-1][source + "blocked"]),
                                         (int(not block), int(block)))
                        self.assertEqual(events[59], [])
        rows, events = self.trace(case("peacock", keys, gap=1300))
        self.assertTrue(any(c["damage"] for active in events.values() for c in active))
        self.assertEqual((rows[-1]["hits"], rows[-1]["blocked"]), (0, 0))

    def test_brigade_six_distinct_impacts(self):
        keys = [0] * 4 + [4, 6, 386] + [0] * 116
        rows, events = self.trace(case("parasoul", keys))
        self.assertEqual([sum(c["child"] == 60 for c in events[t]) for t in range(46, 77, 6)],
                         [1, 2, 3, 4, 5, 6])
        changes = [k for k in range(1, len(rows)) if rows[k]["hits"] != rows[k - 1]["hits"]]
        self.assertEqual(changes, [71, 78, 83, 90, 95, 102])
        self.assertEqual((rows[71]["p2_stop"], rows[102]["p2_life"]), (9, 13484))
        self.assertEqual(events[118], [])

    def test_scene_reset_and_checked_backend(self):
        keys = [0] * 4 + [4, 6, 66] + [0] * 50
        trial = case("peacock", keys)
        rows, events = self.trace(trial)
        self.assertEqual(events[24][0]["child"], 22)
        self.assertEqual((rows[34]["p2_move"], rows[34]["p2_stop"], rows[34]["p2_life"]),
                         (213, 11, 15150))
        self.assertEqual(rows[47]["p2_pose"], 703)
        self.assertEqual(events[55], [])
        shadow = case("peacock", [0] * 4 + [4, 5, 65] + [0] * 41)
        _, drops = self.trace(shadow)
        self.assertEqual([item["child"] for item in drops[31]], [32, 33])
        self.assertEqual(drops[31][1]["y"], 706)
        self.assertEqual(self.trace(trial), (rows, events))
        self.assertEqual(self.trace(trial, self.oracle(RosterReference)), (rows, events))

    def test_refuses_unproven_interactions(self):
        keys = [0] * 4 + [4, 6, 66] + [0] * 27
        trial = case("peacock", keys, opponent="peacock")
        trial["frames"][4:7] = [(4, 4), (6, 5), (66, 65)]
        with self.assertRaisesRegex(UnsupportedTransition, "opposing projectile"):
            list(self.engine.run_case(trial))
        fresh = case("peacock", keys)
        replay = self.engine.run_case(fresh)
        for _ in range(24):
            next(replay)
        self.engine.native.put(0xC5EFE4, "I", 17)
        with self.assertRaisesRegex(UnsupportedTransition, "prior draws"):
            next(replay)
        self.assertEqual(self.trace(fresh)[1][24][0]["child"], 22)


if __name__ == "__main__":
    Projectiles.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
