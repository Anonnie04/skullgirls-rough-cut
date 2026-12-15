"""Original-only checks on the paired roster fixture and its optional fast path."""

from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from filia_original import options
from filia_inventory import mirror
from filia_reference import FiliaReference, UnsupportedTransition
from original_floor import bits
from roster_anchors import configure
from roster_categories import configure as configure_categories
from roster_predicates import configure as configure_predicates
from roster_fast import FastRosterReference
from roster_reference import RosterReference
import roster_animation_flags as animation
import roster_rushhour
import roster_throw_camera
import roster_visuals


def inputs(keys, *, side=1, right=True, opponent="parasoul", gap=95, tech=None):
    pairs = [(k, 144 if tick == tech else 0) for tick, k in enumerate(keys)]
    return dict(character="parasoul", opponent=opponent, player=side, gap=gap,
                facing_right=right if side == 1 else not right,
                frames=[pair if side == 1 else pair[::-1] for pair in pairs])


def flag_reads(node, flag):
    if isinstance(node, dict):
        return any(flag_reads(value, flag) for value in node.values())
    if not isinstance(node, list):
        return False
    if len(node) == 5 and type(node[1]) is bool:
        return [32, bits(flag)] in (node[2:] if node[1] else node[2:4])
    return any(flag_reads(value, flag) for value in node)


class OriginalRoster(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        cls.settings = (args.exe, args.dump, args.data, args.modules)
        cls.game = RosterReference(*cls.settings)

    def test_solo_effect_filter(self):
        for fighter in ("parasoul", "peacock"):
            table = self.game.table(fighter)
            for move in table.moves[:table.supported.stop]:
                self.assertFalse(flag_reads(move, 18), (fighter, move["name"]))
        self.assertTrue({8, 25} <= self.game.table("parasoul").visual)
        self.assertFalse({32, 33, 34, 60} & self.game.table("parasoul").visual)
        self.assertFalse({28, 29, 30, 49, 52} & self.game.table("peacock").visual)

    def test_seven_step_command(self):
        table = self.game.table("bigband")
        self.assertTrue(any(len(e["condition"]["steps"]) == 7 for e in table.moves[table.stand]["transitions"]))
        case = dict(inputs([0] * 4 + [16] + [0] * 15), character="bigband", opponent="bigband")
        rows = list(self.game.run_case(case))
        self.assertEqual(rows[0]["move"], table.stand)
        self.assertEqual(rows[-1]["hits"], 1)

    def test_post_hit_callback_scope(self):
        game = RosterReference(*self.settings)
        from unicorn import UC_HOOK_CODE
        cpu = game.native.cpu
        reads = []
        # The first post-hit child lookup must not run in an accepted
        # noncontact probe. A connected jab is a positive hook control.
        def record(raw, address, size, data):
            reads.append(address)

        handle = cpu.hook_add(UC_HOOK_CODE, record, begin=0x4A11C1, end=0x4A11C1)
        self.addCleanup(cpu.hook_del, handle)
        command = [0] * 4 + [4] * 36 + [264] + [0] * 30
        far = inputs(command, gap=780)
        baseline = []
        with self.assertRaises(UnsupportedTransition) as stop:
            baseline.extend(game.run_case(far))
        self.assertTrue(roster_visuals.affects("parasoul", str(stop.exception)))
        self.assertFalse(roster_visuals.affects("umbrella", str(stop.exception)))
        roster_visuals.configure(game)
        rows = list(game.run_case(far))
        self.assertEqual(rows[:len(baseline)], baseline)
        self.assertIn(184, {r["move"] for r in rows})
        self.assertEqual((rows[-1]["hits"], rows[-1]["p2_life"]), (0, 15500))
        self.assertFalse(reads)
        with self.assertRaisesRegex(UnsupportedTransition, "descriptor in move 184"):
            list(game.run_case(inputs(command, gap=95)))
        self.assertFalse(reads)
        jab = list(game.run_case(inputs([0] * 4 + [16] + [0] * 9)))
        self.assertEqual(jab[-1]["hits"], 1)
        self.assertEqual(reads, [0x4A11C1])

    def test_umbrella_splash_scope(self):
        game = FastRosterReference(*self.settings)
        table = game.table("umbrella")
        self.assertNotIn(42, table.visual)
        child = table.fighter["children"][42]
        self.assertTrue(roster_visuals._splash(table))
        for effect in ([1, False, [4, bits(10)], [0, 0], [1, 1]],
                       [1, False, [0, bits(1)], [0, 0], [9, 1]]):
            with patch.dict(child, entity_scripts=[[effect]]):
                self.assertFalse(roster_visuals._splash(table))
        roster_visuals.configure(game)
        self.assertIn(42, game.table("umbrella").visual)
        self.assertFalse({47, 57, 66} & table.visual)
        case = dict(inputs([0] * 4 + [8] * 4 + [0] * 4 + [64] + [0] * 94, gap=1300),
                    character="umbrella", opponent="umbrella")
        rows = list(game.run_case(case))
        self.assertTrue({171, 174} <= {r["move"] for r in rows})
        self.assertEqual(rows[-1]["hits"], 0)

    def test_animation_effect_limits(self):
        game = FastRosterReference(*self.settings)
        table = game.table("msfortune")
        child = table.fighter["children"][13]
        self.assertTrue(animation._local(child, table.boxes))
        for mutation in ([1, False, [4, bits(2)], [0, 0], [1, 1]],
                         [1, False, [0, 0], [0, 0], [40, bits(14)]],
                         [1, False, [0, 0], [0, 0], [9, 1]],
                         [118, False, [0, 0], [0, 0], [1, 1]]):
            with patch.dict(child, entity_scripts=[[mutation]]):
                self.assertFalse(animation._local(child, table.boxes))
        frame = child["moves"][0]["tick"]["frame"]
        for mutation in (dict(hit={"damage": 1}), dict(spawns=[{"child": 14}])):
            with patch.dict(frame, **mutation):
                self.assertFalse(animation._local(child, table.boxes))
        for owner in (table.fighter, table.fighter["children"][0]):
            with patch.dict(owner, entity_scripts=[[[18, True, [1, 2], [0, 0], [32, bits(18)]]]]):
                self.assertFalse(animation._verified(table, "msfortune"))
        self.assertFalse(animation._local(table.fighter["children"][14], table.boxes))
        # Flag 19 is a second visual signal on Painwheel and Double. It is
        # gameplay state for Ms. Fortune's Headsplosion.
        self.assertTrue(animation._reads_flag(table.moves[210], {bits(19)}))
        painwheel = game.table("painwheel")
        second = painwheel.fighter["children"][13]
        self.assertFalse(animation._local(second, painwheel.boxes))
        self.assertTrue(animation._local(second, painwheel.boxes, animation.PAIRED_FLAGS))
        with patch.dict(painwheel.fighter, entity_scripts=[[[18, True, [32, bits(19)], [0, 0], [0, 0]]]]):
            self.assertFalse(animation._verified(painwheel, "painwheel"))
        valentine = game.table("valentine")
        self.assertFalse(animation._local(valentine.fighter["children"][19], valentine.boxes))
        self.assertFalse(animation.affects("valentine", "tick 7, valentine child 19 in move 100"))
        self.assertFalse(animation.affects("msfortune", "tick 7, msfortune child 14 in move 98"))
        self.assertFalse(animation.affects("msfortune", None))

    def test_animation_effect_replay(self):
        game = FastRosterReference(*self.settings)
        case = dict(inputs([0] * 4 + [1, 0, 1] + [0] * 78, gap=700),
                    character="msfortune", opponent="msfortune")
        prefix = []
        with self.assertRaises(UnsupportedTransition) as stop:
            prefix.extend(game.run_case(case))
        self.assertTrue(animation.affects("msfortune", str(stop.exception)))
        self.assertFalse(animation.affects("double", str(stop.exception)))
        animation.configure(game)
        rows = list(game.run_case(case))
        self.assertEqual(rows[:len(prefix)], prefix)
        self.assertIn(41, {row["move"] for row in rows})
        self.assertLess(rows[-1]["x"], rows[0]["x"])
        for name, ids in animation.EFFECTS.items():
            with self.subTest(character=name):
                table = game.table(name)
                self.assertEqual(animation._verified(table, name), set(ids))
                self.assertTrue(set(ids) <= table.visual)

    def test_parasoul_phalanx_meter(self):
        # s.WK grants at most 1.38889 meter, capped at 100. Its immediate
        # marker checks commands with that new value in the same tick.
        game = self.game
        observed = []
        original = game.collision.extra_fields

        def trace(p, q):
            observed.append(p.slot(0x42))
            return original(p, q)

        for start in (98, 99, 100):
            observed.clear()
            case = dict(inputs([0] * 4 + [4, 6, 386] + [0] * 3), meter=[start, 500])
            with patch.object(game.collision, "extra_fields", trace):
                rows = list(game.run_case(case))
            self.assertEqual(observed[5], start)
            self.assertEqual(rows[6]["move"], 115 if start == 98 else 224)
            self.assertEqual(observed[6], 99.38888549804688 if start == 98 else 100)
            self.assertEqual(observed[9], 99.38888549804688 if start == 98 else 0)

    def test_tech_boundary(self):
        for air in (False, True):
            capture = 19 if air else 11
            start = [0] * 4 + ([8] * 4 + [0] * 4 if air else [])
            for side in (1, 2):
                for right in (False, True):
                    for offset in (13, 14):
                        case = inputs(start + [144] + [0] * 26, side=side, right=right, tech=capture + offset)
                        if air:
                            case["frames"][4:8] = [(8, 8)] * 4
                        rows = list(self.game.run_case(case))
                        prefix = "p2_" if side == 2 else ""
                        with self.subTest(air=air, side=side, right=right, offset=offset):
                            self.assertEqual(next(r["tick"] for r in rows if r[prefix + "holding"]), capture)
                            self.assertEqual(rows[capture + 14][prefix + "move"],
                                             (178 if air else 169) if offset == 13 else (176 if air else 167))
                            self.assertEqual(rows[capture + 15][prefix + "holding"], int(offset == 14))

    def test_umbrella_throw_camera(self):
        game = FastRosterReference(*self.settings)
        configure(game)
        configure_predicates(game)
        case = dict(inputs([0] * 4 + [8] * 4 + [0] * 4 + [144] + [0] * 12),
                    character="umbrella", opponent="umbrella")
        case["frames"][4:8] = [(8, 8)] * 4
        prior = list(game.run_case(case))
        self.assertEqual((prior[20]["x"], prior[20]["p2_x"]), (894, -63))
        self.assertTrue(roster_throw_camera.affects(case, prior, None))
        self.assertFalse(roster_throw_camera.affects(case, prior[:19], None))
        self.assertTrue(roster_throw_camera.affects(case, prior[:19], "interrupted during capture"))
        self.assertFalse(roster_throw_camera.affects(dict(case, character="parasoul"), prior, None))
        roster_throw_camera.configure(game)
        samples = []
        extra = game.collision.extra_fields

        def observe(owner, target):
            samples.append(tuple(owner.slot(i) for i in (15, 16, 17, 18)))
            return extra(owner, target)

        with patch.object(game.collision, "extra_fields", observe):
            rows = list(game.run_case(case))
        self.assertEqual(rows[:20], prior[:20])
        self.assertEqual(samples[19], (907, 2187, 745, 25))
        self.assertEqual((rows[20]["move"], rows[20]["holding"]), (198, 1))
        self.assertEqual((rows[20]["x"], rows[20]["p2_x"]), (1497, 1954))

    def test_rush_hour_exit(self):
        game = FastRosterReference(*self.settings)
        press = [0] * 4 + [4, 6, 50] + [0] * 66
        control = dict(inputs(press, gap=780, opponent="double"), character="double")
        old = list(game.run_case(control))
        self.assertTrue(roster_rushhour.affects(control, old, None))
        self.assertFalse(roster_rushhour.affects(control, old[:6], None))
        self.assertFalse(roster_rushhour.affects(dict(control, character="parasoul"), old, None))
        self.assertEqual(old[72]["x"], -300)
        roster_rushhour.configure(game)
        extra = game.collision.extra_fields
        for side, right, edges, x in ((1, True, (1250, 2530), 950), (1, False, (1220, 2500), 2800),
                                      (2, False, (1252, 2532), 2832), (2, True, (1217, 2497), 917)):
            masks = press if right else list(map(mirror, press))
            case = dict(inputs(masks, side=side, right=right, gap=780,
                               opponent="double" if side == 1 else "filia"), character="double")
            samples = []

            def camera(a, b):
                owner = a if side == 1 else b
                samples.append((owner.slot(15), owner.slot(16), owner.slot(0xA3)))
                return extra(a, b)

            with patch.object(game.collision, "extra_fields", camera):
                rows = list(game.run_case(case))
            with self.subTest(side=side, right=right):
                if side == 1 and right:
                    self.assertEqual(rows[:72], old[:72])
                prefix = "" if side == 1 else "p2_"
                self.assertEqual(samples[72], (*edges, 0))
                self.assertEqual(rows[72][prefix + "move"], 185)
                self.assertEqual(rows[72][prefix + "x"], x)
                # The same native displacement with camera constraints
                # deliberately enabled must stop at the movement limit.
                if side == 1:
                    start = rows[71]["x"]
                    sign = 1 if right else -1
                    bounds = game.table("double").fighter["camera_bounds"]
                    clipped = game.native.step(start, 0, (x - start) * sign, 0, 0, 1,
                                               1.6666667, 1.5, 3, sign, bounds=bounds)
                    self.assertEqual(clipped[0], 1234 if right else 2516)

    def test_umbrella_held_stop(self):
        game = FastRosterReference(*self.settings)
        configure(game)
        configure_predicates(game)
        roster_throw_camera.configure(game)
        for side in (1, 2):
            owner, victim = ("", "p2_") if side == 1 else ("p2_", "")
            for right in (True, False):
                start = [0] * 4 + [144 | (2 if right else 1)] + [0] * 49
                case = dict(inputs(start, side=side, right=right),
                            character="umbrella", opponent="umbrella")
                rows = list(game.run_case(case))
                with self.subTest(side=side, right=right):
                    self.assertEqual(rows[43][owner + "move"], 188)
                    self.assertEqual(rows[43][owner + "hits"], 1)
                    self.assertEqual(rows[43][victim + "life"], 14700)
                    self.assertEqual([r[owner + "stop"] for r in rows[43:49]], [5, 4, 3, 2, 1, 0])
                    self.assertTrue(all(r[owner + "holding"] and not r[victim + "stop"]
                                        for r in rows[43:49]))
                    self.assertEqual([r[owner + "ticks_left"] for r in rows[43:50]], [4] * 6 + [3])
                    self.assertEqual(rows[53][owner + "record"], 4)

    def test_umbrella_release_phase(self):
        # A bounded script probe. Stop at the last state before child
        # 74, then test only the later release record and scheduling.
        # The intermediate child timeline remains unsupported.
        game = RosterReference(*self.settings)
        configure(game)
        configure_predicates(game)
        roster_throw_camera.configure(game)
        create = game.collision.participants

        def participants(*args):
            nonlocal points
            points = create(*args)
            return points

        for side in (1, 2):
            points = None
            case = dict(inputs([0] * 4 + [146] + [0] * 71, side=side),
                        character="umbrella", opponent="umbrella")
            with patch.object(game.collision, "participants", participants):
                list(game.run_case(case))
            owner, victim = points if side == 1 else points[::-1]
            self.assertEqual(owner.current, 189)
            self.assertTrue(owner.holding)
            self.assertEqual(victim.slot(0x40), 14700)
            native, cpu = game.native, game.native.cpu
            snapshot = lambda: [bytes(cpu.mem_read(p.actor, 0x400)) for p in points]
            before = snapshot()
            frame = owner.move["frames"][10]
            native.put(owner.actor + 0x3A4, "ii", 10, 0)
            owner.set(0x3A, 0)
            if frame["sprites"][1] > 1:
                owner.pose = frame["sprites"][1]
            owner.dispatch(frame["script"])
            for variant in frame["variants"]:
                if owner.matches(variant["condition"]):
                    owner.dispatch(variant["script"])
            self.assertEqual(owner.slot(0x6F), -21)
            owner.holding.attach(defer=False)
            self.assertIsNone(owner.holding)
            self.assertEqual((victim.slot(0x34), victim.slot(0x35)), (3, 120))
            self.check_release_order(native, points, owner, before, snapshot())
            for expected in ((2, 120), (1, 120), (0, 119)):
                game.collision.freeze(victim, 0)
                game.collision.tick_stun(victim)
                self.assertEqual((victim.slot(0x34), victim.slot(0x35)), expected)

    def check_release_order(self, native, points, owner, before, after):
        # Run only the native actor-list traversal. Stand in for the two
        # action callbacks with the release snapshot measured just above.
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EDI,
                                      UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP)
        cpu = native.cpu
        calls = []

        def restore(snapshot):
            for point, data in zip(points, snapshot, strict=True):
                cpu.mem_write(point.actor, data)

        def action(cpu, address, size, data):
            sp = cpu.reg_read(UC_X86_REG_ESP)
            actor, = struct.unpack("<I", cpu.mem_read(sp, 4))
            calls.append(actor)
            if actor == owner.actor:
                restore(after)
            cpu.reg_write(UC_X86_REG_ESP, sp + 20)
            cpu.reg_write(UC_X86_REG_EIP, address + size)

        restore(before)
        actors, bp = native.entity + 0x82000, native.stack
        native.put(actors, "II", points[0].actor, points[1].actor)
        native.put(0xC6E0F8, "II", actors, actors + 8)
        cpu.mem_write(bp - 0x500, bytes(0x500))
        cpu.reg_write(UC_X86_REG_EBP, bp)
        cpu.reg_write(UC_X86_REG_ESP, bp - 0x400)
        cpu.reg_write(UC_X86_REG_ECX, actors)
        cpu.reg_write(UC_X86_REG_EDX, 0)
        cpu.reg_write(UC_X86_REG_EDI, owner.viewport.base)
        native.put(bp - 0x178, "I", owner.viewport.base)
        hooks = [cpu.hook_add(UC_HOOK_CODE, action, begin=pc, end=pc) for pc in (0x58C103, 0x58C1A8)]
        try:
            native.run(0x58C040, 0x58C1EE)
        finally:
            for hook in hooks:
                cpu.hook_del(hook)
        victim = next(p for p in points if p is not owner)
        self.assertEqual(calls, [owner.actor, victim.actor])

    def test_incoming_during_launch(self):
        # Stage contact remains latched while velocity has already changed.
        # The original dispatch must choose the airborne list in this case.
        collision = self.game.collision
        native_contact = collision.native_contact
        for vy in (0, 1):
            selected = []

            def probe(attacker, victim):
                self.assertEqual(victim.support, 1)
                victim.set(0x9f, vy)
                animate = victim.animate

                def observe():
                    selected.append(victim.incoming is attacker.hit["scripts"][0])
                    return animate()

                with patch.object(victim, "animate", observe):
                    return native_contact(attacker, victim)

            with patch.object(collision, "native_contact", probe):
                list(self.game.run_case(inputs([0] * 4 + [16] + [0] * 7)))
            self.assertEqual(selected, [bool(vy)])

    def test_filia_ringlet_gregor_branch(self):
        # Observe the original instruction loading the incoming script,
        # independently of the fixture's later victim+0x380 readback.
        from unicorn import UC_HOOK_CODE
        game = FiliaReference(*self.settings)
        cpu = game.native.cpu
        selected = []

        def branch(raw, address, size, data):
            selected.append(address)

        for address in (0x49F1AD, 0x49F1EB):
            handle = cpu.hook_add(UC_HOOK_CODE, branch, begin=address, end=address)
            self.addCleanup(cpu.hook_del, handle)
        for delay, spike, gregor in ((19, 130, 132), (31, 34, 144)):
            masks = [0] * 4 + [4, 6, 18] + [0] * delay + [4, 5, 385] + [0] * 104
            for right in (True, False):
                selected.clear()
                keys = masks if right else list(map(mirror, masks))
                rows = list(game.run(keys, right=right, gap=95, p2_inputs=[0] * len(keys)))
                with self.subTest(delay=delay, right=right):
                    self.assertEqual(selected, [0x49F1AD, 0x49F1EB])
                    self.assertEqual((rows[spike]["hits"], rows[spike]["p2_vy"]), (1, 16))
                    self.assertEqual(rows[gregor - 1]["p2_y"], 0)
                    self.assertEqual(rows[gregor - 1]["p2_vy"], 16)
                    self.assertEqual(tuple(rows[gregor][k] for k in
                                           ("hits", "p2_y", "p2_vy", "p2_life", "p2_stop")),
                                     (2, 0, 8, 14750, 4))

    def test_order_and_acceleration(self):
        cases = [inputs([0] * 4 + [32] + [0] * 40),
                 inputs([0] * 4 + [144] + [0] * 46, side=2, opponent="filia", tech=13),
                 inputs([0] * 4 + [16] + [0] * 30, gap=780, right=False)]
        expected = [list(self.game.run_case(c)) for c in cases]
        fast = FastRosterReference(*self.settings)
        observed = [list(fast.run_case(c)) for c in reversed(cases)]
        self.assertEqual(expected, observed[::-1])
        self.assertEqual(expected[0][-1]["hits"], 1)
        self.assertEqual(expected[1][14]["p2_move"], 169)
        self.assertEqual(expected[1][-1]["life"], 15500)
        self.assertEqual(expected[2][-1]["hits"], 0)

    def test_matchup_gate(self):
        with self.assertRaisesRegex(UnsupportedTransition, "deferred opponent"):
            list(self.game.run_case(inputs([0], opponent="unfinished")))

    def test_named_anchor_scope(self):
        # A single initialized image, exact same inputs before/after the
        # named-point globals. Observe contacts in the control sample too.
        game = FastRosterReference(*self.settings)
        jab = [0] * 4 + [16] + [0] * 35
        guard = inputs(jab, opponent="filia")
        guard["frames"] = [(k, 2 if i >= 9 else 0) for i, (k, _) in enumerate(guard["frames"])]
        controls = [inputs([0] * 4 + [2] * 15 + [0] * 21, gap=780),
                    inputs(jab, side=2, gap=780), inputs(jab, right=False), guard]
        original = [list(game.run_case(c)) for c in controls]
        self.assertNotEqual(original[0][4]["x"], original[0][-1]["x"])
        self.assertEqual(original[1][-1]["p2_hits"], 0)
        self.assertEqual(original[2][-1]["hits"], 1)
        self.assertEqual(original[3][-1]["blocked"], 1)
        configure(game)
        self.assertEqual(original, [list(game.run_case(c)) for c in controls])
        for opponent, expected in (("parasoul", (1560, 457)), ("filia", (1603, 296))):
            case = inputs([0] * 4 + [8] * 4 + [0] * 4 + [144] + [0] * 7, opponent=opponent)
            case["frames"][4:8] = [(8, 8)] * 4
            last = list(game.run_case(case))[-1]
            self.assertEqual((last["tick"], last["move"], last["holding"]), (19, 176, 1))
            self.assertEqual((last["p2_x"], last["p2_y"]), expected)

    def test_random_predicate(self):
        # Compare the unaltered Umbrella throw variant against direct draws
        # from FUN_0048BE70, including consumption of the original RNG state.
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EAX
        game = self.game
        table = game.table("umbrella")
        game.collision.sides = table, table
        game.collision.meter = (500, 500)
        configure_predicates(game)
        actor, _ = game.collision.participants(game, True, 1500, 780)
        variant, = (v for v in table.moves[199]["frames"][8]["variants"] if any(
            e[2] == [4, bits(90)] for e in v["condition"]["steps"][0]["tests"]))
        native, cpu = actor.native, actor.native.cpu
        outcomes = set()
        for seed in range(100):
            native.put(0xC5EFE4, "I", seed)
            native.put(native.stack, "I", native.stop)
            cpu.reg_write(UC_X86_REG_ESP, native.stack)
            cpu.reg_write(UC_X86_REG_ECX, 90)
            native.run(0x48BE70, native.stop)
            draw = cpu.reg_read(UC_X86_REG_EAX)
            after = bytes(cpu.mem_read(0xC5EFE4, 4))
            native.put(0xC5EFE4, "I", seed)
            result = actor.matches(variant["condition"], buffered=True)
            self.assertEqual(bytes(cpu.mem_read(0xC5EFE4, 4)), after)
            self.assertEqual(result, draw == 8, (seed, draw))
            outcomes.add(result)
        self.assertEqual(outcomes, {False, True})

    def test_dynamic_categories(self):
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EAX
        game = FastRosterReference(*self.settings)
        native, cpu = game.native, game.native.cpu
        # Compare the ordinary participant setup on both sides of the
        # category replay. The uninitialized image has no empty-map head.
        control = list(game.run_case(inputs([0])))
        original = bytes(cpu.mem_read(0xC60314, 8))
        configure_categories(game)
        table = game.table("annie")
        game.collision.sides = table, table
        game.collision.meter = (500, 500)
        tag = 2929121622

        def pair():
            points = game.collision.participants(game, True, 1500, 780)
            for point in points:
                point.set(0x27, 118)
                native.put(point.actor + 0x2EC, "I", table.prepare(118))
            return points

        def tagged(point):
            native.put(native.stack, "III", native.stop, tag, point.actor)
            cpu.reg_write(UC_X86_REG_ECX, table.definitions[118])
            cpu.reg_write(UC_X86_REG_ESP, native.stack)
            native.run(0x69DC70, native.stop)
            return bool(cpu.reg_read(UC_X86_REG_EAX) & 255)

        # Both characters use the same move definition. Only the actor
        # dispatching 118/119 should gain or lose the dynamic tag.
        p, q = pair()
        add = [118, False, [1, 39], [36, tag], [1, 58]]
        self.assertFalse(tagged(p) or tagged(q))
        p.dispatch([add])
        self.assertEqual((tagged(p), tagged(q)), (True, False))
        q.dispatch([add])
        p.dispatch([[119, *add[1:]]])
        self.assertEqual((tagged(p), tagged(q)), (False, True))
        self.assertFalse(any(map(tagged, pair())))
        for fighter in ("annie", "marie"):
            for side in (1, 2):
                case = dict(inputs([0] * 4 + [16] + [0] * 35, side=side),
                            character=fighter, opponent=fighter)
                last = list(game.run_case(case))[-1]
                self.assertEqual(last["hits" if side == 1 else "p2_hits"], 1)
        self.assertEqual(list(game.run_case(inputs([0]))), control)
        self.assertEqual(bytes(cpu.mem_read(0xC60314, 8)), original)


if __name__ == "__main__":
    OriginalRoster.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
