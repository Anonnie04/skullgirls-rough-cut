"""Regression checks for frozen inputs, original timelines, controls and host outcomes."""

from argparse import Namespace
import hashlib
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import roster_spawn_regression as gate


def sample(ident="shot", **overrides):
    case = dict(id=ident, character="parasoul", player=1, frames=[[0, 0], [16, 0], [0, 0]],
                facing_right=True, expected_move=211, opponent="filia", intent="move")
    case.update(overrides)
    return case


def mismatch(t, field="p2_life", value=15000):
    return dict(status="different", checked=3, reference_bank="b" * 64, differing_fields={field: 1},
                first=dict(tick=t, differences={field: [15500, value]}, inputs=sample()["frames"][:t+1]))


MATCH = dict(status="matched", checked=3, reference_bank="b" * 64)


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.prior = {
            "other": (sample("other"), mismatch(2)),
            "control": (sample("control"), MATCH),
            "shot": (sample(control_id="control", intent="reject"), mismatch(1)),
            "miss": (sample("miss"), dict(status="unreached")),
        }
        self.targets = {"shot": (45, "direct"), "miss": (66, "tear contact")}

    def test_scope_is_based_on_earlier_child_requests(self):
        primary, rows = gate.select(self.prior, self.targets, "targets", re.compile("."))
        self.assertEqual(primary, {"shot", "miss"})
        self.assertEqual(list(rows), ["control", "shot", "miss"])
        primary, rows = gate.select(self.prior, self.targets, "differences", re.compile("."))
        self.assertEqual(primary, {"shot"})
        self.assertEqual(list(rows), ["control", "shot"])
        primary, rows = gate.select(self.prior, self.targets, "full", re.compile("."))
        self.assertEqual(list(rows), list(self.prior))

    def test_filtered_run_needs_controls_in_original_order(self):
        _, rows = gate.select(self.prior, self.targets, "full", re.compile("^shot$"))
        self.assertEqual(list(rows), ["control", "shot"])
        gate.check_inputs(self.prior, rows, rows)
        gate.check_inputs(self.prior, rows, self.prior)
        for subset in ({"shot": self.prior["shot"]}, dict(reversed(list(rows.items()))),
                       dict(rows, extra=(sample("extra"), MATCH))):
            with self.assertRaises(ValueError):
                gate.check_inputs(self.prior, rows, subset)

    def test_change_of_intent_setup_or_buttons_fails(self):
        for change in (dict(intent="move"), dict(control_id="other"), dict(expected_move=212),
                       dict(player=2), dict(facing_right=False), dict(opponent="parasoul"),
                       dict(frames=[[0, 0], [0, 16], [0, 0]]), dict(meter=[1, 0])):
            rows = dict(self.prior)
            rows["shot"] = (dict(self.prior["shot"][0], **change), MATCH)
            with self.assertRaises(ValueError):
                gate.check_inputs(self.prior, self.prior, rows)

    def test_unresolved_control_stops_export(self):
        del self.prior["control"]
        with self.assertRaises(ValueError):
            gate.select(self.prior, self.targets, "differences", re.compile("."))

    def test_baseline_pin_rejects_changed_result(self):
        data = dict(inputs_sha256="x", comparator_sha256="y", reference_key="q", compared_fields=[],
                    results=[MATCH])
        with patch.object(gate.spawn, "load", return_value=(data, self.prior)):
            with self.assertRaisesRegex(ValueError, "baseline"):
                gate.baseline(Path(), Path(), "parasoul")


class EvidenceTests(unittest.TestCase):
    def test_same_bank_rewrite_and_w24_rewrite_fail(self):
        with tempfile.TemporaryDirectory() as folder:
            cache = Path(folder)
            case = sample()
            entries = {}
            h = hashlib.sha256()
            for bank, payload in (("b", b"frozen original"), ("a", b"prefix")):
                row = dict(MATCH, reference_bank=bank * 64)
                path = cache / row["reference_bank"] / (gate.runner.key(case) + ".z")
                path.parent.mkdir()
                path.write_bytes(zlib.compress(payload, level=1))
                entries[bank] = ({"shot": (case, row)}, path, payload)
                h.update(hashlib.sha256(payload).digest())
            args = ("parasoul", cache, entries["b"][0], entries["a"][0], {"shot"})
            with patch.dict(gate.PINS, {"parasoul": ("", h.hexdigest())}):
                gate.pin_traces(*args)
                for _, path, payload in entries.values():
                    path.write_bytes(zlib.compress(payload + b"!"))
                    with self.assertRaisesRegex(ValueError, "frozen x86 traces changed"):
                        gate.pin_traces(*args)
                    path.write_bytes(zlib.compress(payload, level=9))
                    gate.pin_traces(*args)

    def test_changed_second_player_and_truncation_detected(self):
        old = [{"tick": i, "p2_y": 4.5} for i in range(3)]
        for new in (old[:2], [dict(old[0], p2_y=4.5000001), *old[1:]]):
            with patch.object(gate.spawn, "selected_bank", return_value=MATCH["reference_bank"]), \
                 patch.object(gate, "original", side_effect=(new, old, old[:1])):
                errors = gate.check_original(sample(), mismatch(1), MATCH, MATCH,
                                             (Path("old"), Path("new")), {}, True)
            self.assertTrue(any("Original" in problem for problem in errors))

    def test_frozen_stop_checked_even_if_entire_baseline_is_unchanged(self):
        rows = [{"tick": 0, "x": 50}, {"tick": 1, "x": 51}]
        with patch.object(gate, "original", side_effect=(rows, [dict(rows[0], x=49)])):
            errors = gate.check_original(sample(), MATCH, MATCH, MATCH, (Path(), Path()), {}, False)
        self.assertTrue(any(s.startswith("W24 ") for s in errors))
        self.assertIn("Incomplete spawned-object original", errors)

    def test_changed_source_cannot_relabel_stale_bank(self):
        with patch.object(gate.spawn, "selected_bank", return_value="c"*64):
            errors = gate.check_original(sample(), MATCH, MATCH, None, (Path(), Path()), {}, True)
        self.assertEqual(errors, ["Stale original bank"])


class TearChainTests(unittest.TestCase):
    def setUp(self):
        self.case = sample("parasoul.vs-filia.p1.rapid-l.projectile.r")
        self.prior = [dict(tick=t, hits=1, p2_stop=0, p2_life=15100, p2_pose=703,
                           p2_move=214, p2_vx=5, x=22) for t in range(279)]
        self.rows = list(self.prior)
        self.rows[187] = dict(self.prior[187], hits=2, p2_stop=8, p2_life=14500,
                              p2_pose=702, p2_move=213, p2_vx=13)
        sources = {"roster_tear_chain.py": gate.TEAR_SOURCE}
        self.bank = gate.runner.key(sources)
        self.report = dict(reference_key=self.bank, reference_hashes=sources)
        self.pin = {self.case["id"]: gate.runner.key(self.rows)}

    def check(self, *, old="b" * 64, current=None, case=None):
        with patch.dict(gate.TEAR_ROWS, self.pin):
            return gate.check_tear_chain(case or self.case, self.prior, self.rows, self.report, old, current or self.bank)

    def test_official_rules_and_scope(self):
        gate.check_rules()
        self.assertEqual(len(gate.TEAR_ROWS), 8)
        self.assertTrue(all(k.startswith("parasoul.") and ".rapid-l.projectile." in k for k in gate.TEAR_ROWS))
        text = Path(gate.runner.__file__).read_text(encoding="utf-8")
        modified = text.replace('if intent == "reject":', 'if False:')
        self.assertNotEqual(gate.grading_hash(modified), gate.GRADING)
        self.assertEqual(gate.grading_hash(text + "\n# unrelated\n"), gate.GRADING)

    def test_new_bank_requires_the_registered_adapter(self):
        self.assertIsNone(self.check())
        self.assertTrue(self.check(case=sample("parasoul.vs-filia.p1.rapid-h.projectile.r")))
        self.assertTrue(self.check(old=self.bank))
        self.assertTrue(self.check(current="c"*64))
        self.report["reference_hashes"]["roster_tear_chain.py"] = "c" * 64
        self.assertTrue(self.check())

    def test_changed_lead_in_extra_field_and_unexplained_suffix(self):
        self.rows[186] = dict(self.prior[186], x=21)
        self.assertIn("earlier", self.check())
        self.rows[186] = self.prior[186]
        self.rows[187]["x"] = 21
        self.assertIn("fields", self.check())
        self.rows[187]["x"] = 22
        self.rows[278] = dict(self.prior[278], x=21)
        self.assertIn("observations", self.check())

    def test_default_does_not_authorize_a_known_change(self):
        self.case["frames"] = [[0, 0]] * 279
        for approved in (None, set()):
            with patch.dict(gate.TEAR_ROWS, self.pin), \
                 patch.object(gate.spawn, "selected_bank", return_value=self.bank), \
                 patch.object(gate, "original", side_effect=(self.rows, self.prior, self.prior[:176])):
                errors = gate.check_original(self.case, MATCH, dict(MATCH, reference_bank=self.bank), MATCH,
                                             (Path(), Path()), self.report, True, approved)
            if approved is None:
                self.assertIn("187", errors[0])
            else:
                self.assertFalse(errors)
                self.assertEqual(approved, {self.case["id"]})


class WeightFacingTests(unittest.TestCase):
    def test_direction_epoch_and_bank_for_filias_side(self):
        ident = "peacock.vs-filia.p2.taunt-heavy-drop.projectile.r"
        self.assertEqual(len(gate.WEIGHT_ROWS), 8)
        self.assertIn(ident, gate.WEIGHT_ROWS)
        case = sample(ident, player=2, character="peacock")
        base = [dict(tick=i, p2_hits=1, stop=0, life=14200, move=277, pose=763,
                     ticks_left=35, facing=1, vx=-4, vy=0.5) for i in range(631)]
        rows = list(base)
        rows[422] = dict(tick=422, p2_hits=2, stop=11, life=14000, move=272, pose=757,
                         ticks_left=2, facing=0, vx=8, vy=12)
        hashes = {"roster_weight_facing.py": gate.WEIGHT_SOURCE}
        key = gate.runner.key(hashes)
        report = dict(reference_key=key, reference_hashes=hashes)

        def problem():
            return gate.check_weight_facing(case, base, rows, report, "c"*64, key)
        with patch.dict(gate.WEIGHT_ROWS, {ident: gate.runner.key(rows)}):
            self.assertIsNone(problem())
            case["facing_right"] = False
            self.assertIn("fields", problem())
            case["facing_right"] = True
            rows[420] = dict(base[420], vx=8)
            self.assertIn("earlier", problem())
            rows[420] = base[420]
            rows[600] = dict(base[600], x=2)
            self.assertIn("observations", problem())
            hashes["roster_weight_facing.py"] = "a"*64
            self.assertIn("bank", problem())

    def test_banks_cannot_be_exchanged_between_families(self):
        case = sample("peacock.vs-peacock.p1.taunt-heavy-drop.projectile.r")
        self.assertTrue(gate.check_tear_chain(case, [], [], {}, "", ""))
        self.assertTrue(gate.check_weight_facing(sample(next(iter(gate.TEAR_ROWS))), [], [], {}, "", ""))


class LaserTagTests(unittest.TestCase):
    def test_laser_weight_delay_and_mirror_controls(self):
        self.assertEqual(len(gate.LASER_ROWS), 48)
        for move in (162, 163, 164):
            for opponent in ("filia", "robofortune"):
                for mode in ("special", "release"):
                    name = "lmh"[move-162]
                    ident = f"robofortune.vs-{opponent}.p2.s-laser-{name}.{mode}.l"
                    self.assertIn(ident, gate.LASER_ROWS)
                    case = sample(ident, character="robofortune", player=2, facing_right=False,
                                  expected_move=move, opponent=opponent)
                    tick = 24 if move < 164 else 36 if opponent == "robofortune" else 37
                    self.assertEqual(gate.laser_tick(case), tick + (90 if mode == "release" else 0))
                    case["expected_move"] += 3
                    self.assertIn("Unexpected", gate.check_laser_tags(case, [], [], {}, "", ""))

    def test_laser_contact_records_and_complete_suffix(self):
        ident = "robofortune.vs-filia.p2.s-laser-h.release.l"
        case = sample(ident, character="robofortune", player=2, facing_right=False, expected_move=164)
        prior = [dict(tick=i, p2_hits=0, life=15500) for i in range(252)]
        rows = list(prior)
        rows[127] = dict(tick=127, p2_hits=1, life=15250, stop=4, move=209, pose=694, record=1,
                         ticks_left=1, vx=16)
        hashes = {"roster_laser_tags.py": gate.LASER_SOURCE}
        key = gate.runner.key(hashes)
        report = dict(reference_key=key, reference_hashes=hashes)

        def problem():
            return gate.check_laser_tags(case, prior, rows, report, "c"*64, key)
        with patch.dict(gate.LASER_ROWS, {ident: gate.runner.key(rows)}):
            self.assertIsNone(problem())
            rows[126] = dict(prior[126], life=15250)
            self.assertIn("earlier", problem())
            rows[126] = prior[126]
            rows[127]["vx"] *= -1
            self.assertIn("fields", problem())
            rows[127]["vx"] *= -1
            rows[251] = dict(prior[251], stop=3)
            self.assertIn("observations", problem())
            hashes["roster_laser_tags.py"] = "a"*64
            self.assertIn("bank", problem())


class ReleaseStopTests(unittest.TestCase):
    def test_ground_air_and_both_victim_ports(self):
        self.assertEqual(len(gate.RELEASE_ROWS), 24)
        for ident in gate.RELEASE_ROWS:
            air = ".air-grab." in ident
            player = 2 if ".p2." in ident else 1
            case = sample(ident, category="throw", character="umbrella", player=player,
                          expected_move=198 if air else 187)
            start, length = (72, 177) if air else (76, 169)
            victim = "p2_" if player == 1 else ""
            stop, record, vy = (victim+key for key in ("stop", "record", "vy"))
            prior = [{"tick": i, record: 20, vy: 0, stop: max(0, 3+start-i)} for i in range(length)]
            rows = [dict(row) for row in prior]
            for i in range(3):
                rows[start+i][stop] -= 1
            rows[start+3].update({record: 45, vy: -1.5})
            hashes = {"roster_release_stop.py": gate.RELEASE_SOURCE}
            key = gate.runner.key(hashes)
            report = dict(reference_key=key, reference_hashes=hashes)
            with self.subTest(ident=ident), patch.dict(gate.RELEASE_ROWS, {ident: gate.runner.key(rows)}):
                def problem():
                    return gate.check_release_stop(case, prior, rows, report, "a"*64, key)
                self.assertIsNone(problem())
                rows[start-1][stop] -= 1
                self.assertIn("earlier", problem())
                rows[start-1][stop] += 1
                rows[start+1][record] += 1
                self.assertIn("fields", problem())
                rows[start+1][record] -= 1
                rows[start+3][record] = 20
                self.assertIn("helper", problem())
                rows[start+3][record] = 45
                rows[-1][vy] = 1
                self.assertIn("observations", problem())
                hashes["roster_release_stop.py"] = "c"*64
                self.assertIn("bank", problem())

    def test_misses_and_techs_cannot_use_a_release_exception(self):
        for kind in ("tech", "miss"):
            ident = f"umbrella.vs-filia.p1.forward-{kind}.throw.r"
            case = sample(ident, character="umbrella", category="throw")
            self.assertIn("Unexpected", gate.check_release_stop(case, [], [], {}, "", ""))
            approved = set()
            bank = "c"*64
            with patch.object(gate.spawn, "selected_bank", return_value=bank), \
                 patch.object(gate, "original", side_effect=([{"tick": 0, "stop": 1}], [{"tick": 0, "stop": 0}])):
                errors = gate.check_original(case, MATCH, dict(MATCH, reference_bank=bank), None,
                                             (Path(), Path()), {}, True, approved_release=approved)
            self.assertTrue(errors)
            self.assertFalse(approved)


class ContactMotionTests(unittest.TestCase):
    def test_frozen_offsets_and_contact_prefixes(self):
        self.assertEqual(len(gate.MOTION_ROWS), 32)
        for ident in gate.MOTION_ROWS:
            with self.subTest(ident=ident):
                annie = ident.startswith("annie.")
                player = 2 if ".p2." in ident else 1
                owner, victim = ("", "p2_") if player == 1 else ("p2_", "")
                move, delay, displacement = (207, 9, 120) if annie else (127, 40, 40)
                tick = gate.MOTION_ROWS[ident][0]
                case = sample(ident, character=ident.split(".")[0], player=player,
                              frames=[[0, 0]] * (tick+delay+1))
                old = [{"tick": i, owner+"move": move, owner+"hits": int(i >= tick-1),
                        victim+"stop": max(0, delay-1+tick-i) if i >= tick-1 else 0, victim+"y": 0}
                       for i in range(len(case["frames"]))]
                new = [{**row, victim+"y": displacement if i >= tick else 0} for i, row in enumerate(old)]
                hashes = {"roster_contact_motion.py": gate.MOTION_SOURCE}
                key = gate.runner.key(hashes)
                report = dict(reference_key=key, reference_hashes=hashes)
                with patch.dict(gate.MOTION_ROWS, {ident: (tick, gate.runner.key(new))}):
                    def problem():
                        return gate.check_contact_motion(case, old, new, report, "a"*64, key)
                    self.assertIsNone(problem())
                    new[tick-1][victim+"y"] = displacement
                    self.assertIn("earlier", problem())
                    new[tick-1][victim+"y"] = 0
                    new[tick+delay-1][victim+"stop"] = 2
                    self.assertIn("frozen", problem())
                    new[tick+delay-1][victim+"stop"] = 0
                    new[-1][owner+"hits"] += 1
                    self.assertIn("observations", problem())
                    hashes["roster_contact_motion.py"] = "c"*64
                    self.assertIn("bank", problem())


class WallImpactTests(unittest.TestCase):
    def setUp(self):
        self.hashes = {"roster_wall_impact.py": gate.WALL_SOURCE}
        self.bank = gate.runner.key(self.hashes)
        self.report = dict(reference_key=self.bank, reference_hashes=self.hashes)

    def flight(self, ident):
        _, opponent, port, _, _, facing = ident.split(".")
        player = int(port[-1])
        mirror = opponent == "vs-marie"
        case = sample(ident, character="marie", opponent=opponent[3:], player=player, category="throw",
                      intent="throw", expected_move=149, primary_target=147, facing_right=facing == "r",
                      frames=[[0, 0]] * 177)
        victim = "p2_" if player == 1 else ""
        sign = 1 if (player, facing) in ((1, "r"), (2, "l")) else -1
        impact = 155 if mirror else 156
        before = [{"tick": i, victim+"move": 320 if mirror else 293, victim+"vx": 62*sign,
                   victim+"x": 100+i, victim+"y": 10+i, victim+"stop": 0} for i in range(177)]
        rows = [dict(row) for row in before]
        for age, row in enumerate(rows[impact:]):
            for field, value in dict(move=299 if mirror else 272, pose=658 if mirror else 757, record=1,
                                     ticks_left=1 if age == 21 else 2, stop=max(20-age, 0),
                                     x=99+impact, y=9+impact, vx=-2*sign, vy=0).items():
                row[victim+field] = value
        return case, before, rows, impact, victim

    def test_both_ports_directions_and_timer_boundaries(self):
        self.assertEqual(len(gate.WALL_ROWS), 8)
        for ident in gate.WALL_ROWS:
            case, before, rows, tick, victim = self.flight(ident)
            with self.subTest(ident=ident), patch.dict(gate.WALL_ROWS, {ident: gate.runner.key(rows)}):
                def problem():
                    return gate.check_wall_impact(case, before, rows, self.report, "a"*64, self.bank)
                self.assertIsNone(problem())
                rows[tick-1][victim+"x"] += 1
                self.assertIn("earlier", problem())
                rows[tick-1][victim+"x"] -= 1
                for index, field in ((tick, "stop"), (tick+8, "stop"), (tick+20, "stop"),
                                     (tick+20, "ticks_left"), (176, "ticks_left"), (tick, "vx")):
                    rows[index][victim+field] += 1
                    self.assertIn("timer", problem())
                    rows[index][victim+field] -= 1
                rows[tick]["extra"] = True
                self.assertIn("fields", problem())
                del rows[tick]["extra"]
                before[0]["extra"] = rows[0]["extra"] = True
                self.assertIn("observations", problem())

    def test_fresh_bank_and_independent_opt_in(self):
        ident = "marie.vs-filia.p2.air-grab.throw.r"
        case, before, rows, tick, _ = self.flight(ident)
        with patch.dict(gate.WALL_ROWS, {ident: gate.runner.key(rows)}), \
             patch.object(gate.spawn, "selected_bank", return_value=self.bank):
            for approved in (None, set()):
                with patch.object(gate, "original", side_effect=(rows, before, before[:138])):
                    errors = gate.check_original(case, MATCH, dict(MATCH, reference_bank=self.bank), MATCH,
                                                 (Path(), Path()), self.report, True, approved_motion=set(),
                                                 approved_wall=approved)
                if approved is None:
                    self.assertIn(str(tick), errors[0])
                else:
                    self.assertFalse(errors)
                    self.assertEqual(approved, {ident})
            self.assertIn("bank", gate.check_wall_impact(case, before, rows, self.report, self.bank, self.bank))
            self.hashes["roster_wall_impact.py"] = "c"*64
            self.assertIn("bank", gate.check_wall_impact(case, before, rows, self.report, "a"*64, self.bank))

    def test_cannot_change_other_throws_or_erase_outcome_failures(self):
        for kind in ("air-tech", "air-miss", "forward-grab"):
            case = sample(f"marie.vs-filia.p1.{kind}.throw.r", character="marie", category="throw")
            self.assertIn("Unexpected", gate.check_wall_impact(case, [], [], {}, "", ""))
            approved = set()
            with patch.object(gate.spawn, "selected_bank", return_value=self.bank), \
                 patch.object(gate, "original", side_effect=([{"stop": 20}], [{"stop": 0}])):
                errors = gate.check_original(case, MATCH, dict(MATCH, reference_bank=self.bank), None,
                                             (Path(), Path()), self.report, True, approved_wall=approved)
            self.assertTrue(errors)
            self.assertFalse(approved)
        self.assertIn("Lost pass", gate.validate_delta(case, MATCH, dict(MATCH, status="unreached")))


class HostTests(unittest.TestCase):
    def test_lost_pass_earlier_or_new_difference_fails(self):
        for a, b in ((MATCH, mismatch(2)), (mismatch(2), mismatch(1)),
                     (dict(MATCH, status="unreached"), mismatch(2)),
                     (MATCH, dict(MATCH, rollback={})), (MATCH, dict(MATCH, checked=2)),
                     (MATCH, dict(MATCH, checked=4))):
            self.assertTrue(gate.validate_delta(sample(), a, b))
        self.assertFalse(gate.validate_delta(sample(), mismatch(1), mismatch(2)))
        self.assertFalse(gate.validate_delta(sample(), mismatch(1), MATCH))

    def test_mismatches_retain_input_context_and_counts(self):
        b = mismatch(1)
        b["first"]["inputs"] = [[3, 0]]
        self.assertTrue(gate.validate_delta(sample(), mismatch(1), b))
        for fields in ({}, {"p2_life": 3}, {"p2_life": 0}, {"p2_x": 1}):
            self.assertTrue(gate.validate_delta(sample(), mismatch(1), dict(mismatch(1), differing_fields=fields)))

    def test_no_hit_does_not_earn_a_match_and_controls_remain_separate(self):
        args = Namespace(build=Path(), details=True)
        with patch.object(gate.runner.filia, "digest", return_value="a"*64):
            audit = gate.Audit(args)
        for row in (MATCH, dict(MATCH, status="unreached", outcome_error="missing contact"),
                    dict(MATCH, status="unsupported", reason=gate.CONTROL), mismatch(2)):
            audit.record(sample(), mismatch(1), row, (45, "direct"), 1, [])
        audit.record(sample("other"), MATCH, MATCH, None, 0, [])
        self.assertEqual((audit.totals["start"], audit.totals["fixed"], audit.totals["cleared"],
                          audit.totals["missed"], audit.totals["blocked"], audit.totals["open"]),
                         (4, 1, 3, 1, 1, 1))
        self.assertEqual(audit.totals["retained"], 1)
        self.assertEqual(len(audit.details), 5)


if __name__ == "__main__":
    unittest.main()
