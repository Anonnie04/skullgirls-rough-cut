"""Native release visitation, guarded handoffs, and live helper contact."""

import importlib
from pathlib import Path
import struct
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
import roster_special_capture as adapter
import roster_roll_motion


runner = importlib.import_module("compare-roster")


def trial(character, opponent, side, right, *, cancel=False):
    commands = {
        "umbrella": (95, 139 if cancel else 107, (512,)),
        "beowulf": (780, 162, (4, 6, 146)),
        "eliza": (780, 317, (4, 6, 50)),
        "valentine": (780, 317, (4, 5, 49)),
    }
    gap, count, masks = commands[character]
    frames = [[0, 0] for _ in range(count)]
    start = 4
    if cancel:
        frames[4][side] = 256
        start = 18
    for index, keys in enumerate(masks, start):
        if not right:
            keys = (keys & ~3) | ((keys & 1) << 1) | ((keys & 2) >> 1)
        frames[index][side] = keys
    return dict(character=character, opponent=opponent, player=side+1, gap=gap,
                facing_right=right != bool(side), frames=frames)


class Scope(unittest.TestCase):
    def test_only_measured_stops(self):
        case = {"character": "umbrella"}
        self.assertTrue(adapter.affects(case, [], "tick 36, capture in s.HK_Loop"))
        for reason in (None, "tick 36, capture in s.Throw", "tick 36, capture in s.HK_Loop_2",
                       "tick 59, umbrella child 45 in move 144"):
            self.assertFalse(adapter.affects(case, [], reason))
        self.assertFalse(adapter.affects({"character": "eliza"}, [], "tick 36, capture in s.HK_Loop"))
        self.assertFalse(adapter.affects({"character": "valentine"}, [],
                                         "tick 60, capture in Operation_GrabAttempt"))

    def test_delegates_other_captures_and_rejects_unlinked_owner(self):
        original = Mock(return_value="ordinary")
        scene = SimpleNamespace(capture=original)
        game = SimpleNamespace(collision=scene)
        adapter.configure(game)
        installed = scene.capture
        adapter.configure(game)
        self.assertIs(scene.capture, installed)
        owner = SimpleNamespace(tables=SimpleNamespace(arguments=(None, None, "umbrella")),
                                current=186, move={"name": "s.Throw"})
        target = SimpleNamespace(holding=None, actor=100)
        self.assertEqual(scene.capture(owner, target, [0, 0], 0), "ordinary")
        owner.current = 143
        owner.move = {"name": "s.HK_Loop"}
        owner.holding = None
        owner.actor = 200
        owner.native = SimpleNamespace(cpu=SimpleNamespace(mem_read=lambda addr, size: bytes(size)))
        with self.assertRaisesRegex(adapter.UnsupportedTransition, "unlinked"):
            scene.capture(owner, target, [0, 0], 0)
        original.assert_called_once()


class SpecialCapture(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        runner.init_oracle(args.exe, args.dump, args.data, args.modules, True)
        cls.game = runner.oracle
        adapter.configure(cls.game)
        roster_roll_motion.configure(cls.game)

    def test_umbrella_splat(self):
        for side, right, rival, cancel in ((0, True, "umbrella", False), (1, False, "filia", False),
                                           (0, False, "filia", True), (1, True, "umbrella", True)):
            with self.subTest(side=side, right=right, rival=rival, cancel=cancel):
                case = trial("umbrella", rival, side, right, cancel=cancel)
                rows = list(self.game.run_case(case))
                owner, target = ("p2_", "") if side else ("", "p2_")
                first = 58 if cancel else 36
                stun, airborne = (402, 370) if rival == "umbrella" else (336, 304)
                self.assertEqual([r["tick"] for r in rows if r[owner + "holding"]],
                                 list(range(first, first + 26)))
                self.assertEqual(rows[first][owner + "move"], 144)
                self.assertEqual(rows[first][target + "move"], stun)
                self.assertEqual(rows[first][target + "record"], 21)
                self.assertEqual(rows[first+23][target + "record"], 25)
                self.assertEqual(rows[first+26][target + "move"], airborne)
                self.assertLess(rows[first+26][target + "vy"], 0)
                hp = [r[target + "life"] for r in rows]
                drops = [i for i in range(first, len(rows)) if hp[i] < hp[i-1]]
                self.assertEqual(drops, [first + (30 if rival == "umbrella" else 28)])
                self.assertEqual(hp[drops[0]-1] - hp[drops[0]], 1200)
                self.assertEqual(rows[-1][owner + "hits"], 3 if cancel else 2)

    def test_point_only_adapter_rejects_child_transfer(self):
        # Operation has its own native adapter. This fixture deliberately
        # installs only the earlier point capture and pending motion hooks.
        case = trial("valentine", "filia", 0, True)
        with self.assertRaisesRegex(adapter.UnsupportedTransition, "capture in Operation_GrabAttempt"):
            list(self.game.run_case(case))

    def test_other_handoffs(self):
        for side in (0, 1):
            for name, tick, move in (("beowulf", 40 if not side else 42, 230),
                                     ("eliza", 104, 247)):
                with self.subTest(name=name, side=side):
                    case = trial(name, "filia" if side else name, side, not side)
                    rows = list(self.game.run_case(case))
                    owner, target = ("p2_", "") if side else ("", "p2_")
                    self.assertEqual(rows[tick][owner + "move"], move)
                    self.assertEqual(rows[tick][owner + "hits"], 1)
                    if name == "eliza":
                        self.assertEqual(rows[tick][owner + "holding"], 0)
                        self.assertEqual(rows[-1][owner + "hits"], 18)
                        self.assertEqual(rows[-1][target + "life"], 14140)
                    else:
                        self.assertEqual(rows[-1][owner + "move"], 267)
                        self.assertEqual(rows[-1][owner + "holding"], 1)
                        self.assertGreater(rows[-1][owner + "x"], 1000)

    def test_lunge_frozen_offset(self):
        from unicorn import UC_HOOK_CODE

        game = self.game
        cpu = getattr(game.native.cpu, "cpu", game.native.cpu)
        # Source orientation here is relative to the attacking player.
        # The retained script coordinate differs from the live X until
        # the recipient's next unfrozen scan.
        for rival in ("eliza", "filia"):
            for side, right, x, delta in ((0, True, 2185, -60), (0, False, 1565, 60),
                                          (1, False, 1595, 60), (1, True, 2155, -60)):
                with self.subTest(rival=rival, side=side, right=right):
                    case = trial("eliza", rival, side, right)
                    owner, target = ("p2_", "") if side else ("", "p2_")
                    actor = game.native.entity + 0xA000 + (0 if side else 0x40000)
                    rows, visits = [], []

                    def observe(raw, address, size, extra):
                        def value(offset):
                            return struct.unpack("<f", raw.mem_read(actor + offset, 4))[0]
                        visits.append((len(rows), address, value(0x2F4), value(0x328),
                                       value(0x280), value(0xD0)))

                    cpu.ctl_flush_tb()
                    handles = [cpu.hook_add(UC_HOOK_CODE, observe, begin=pc, end=pc)
                               for pc in (0x58E750, 0x58C828)]
                    try:
                        rows.extend(game.run_case(case))
                    finally:
                        for handle in handles:
                            cpu.hook_del(handle)
                        cpu.ctl_flush_tb()
                    self.assertEqual(visits, [(121, 0x58E750, x, delta, x, 2),
                                              (122, 0x58C828, x, delta, x, 1)])
                    self.assertEqual([rows[i][target + "x"] for i in (121, 122, 123)],
                                     [x, x+delta, x+delta])
                    self.assertEqual([rows[i][target + "stop"] for i in (121, 122, 123)], [2, 1, 0])
                    self.assertEqual(rows[121][owner + "life"], 14300)
                    self.assertEqual(rows[219][owner + "move"], 251)
                    self.assertEqual(rows[-1][owner + "hits"], 18)
                    self.assertEqual(rows[-1][target + "life"], 14140)

    def test_rush_grab_body_edge(self):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_EBP

        game = self.game
        cpu = getattr(game.native.cpu, "cpu", game.native.cpu)
        for rival, first, left, right in (("beowulf", 40, 2187, 2187), ("filia", 42, 2227, 2257)):
            for release in (False, True):
                with self.subTest(rival=rival, release=release):
                    case = trial("beowulf", rival, 0, True)
                    tick = first + 90 * int(release)
                    if release:
                        buttons = [0]*4 + [144]*90 + [148, 150, 2] + [0]*155
                        case["frames"] = [[key, 0] for key in buttons]
                    case["frames"] = case["frames"][:tick+3]
                    rows, visits = [], {}

                    def observe(raw, address, size, extra):
                        # 00497670 returns a single body rectangle. Read both
                        # native arguments just before the inclusive X test.
                        bp = raw.reg_read(UC_X86_REG_EBP)
                        visits[len(rows)] = struct.unpack("<8i", raw.mem_read(bp-0xfc, 32))

                    cpu.ctl_flush_tb()
                    handle = cpu.hook_add(UC_HOOK_CODE, observe, begin=0x49E6F3, end=0x49E6F3)
                    try:
                        rows.extend(game.run_case(case))
                    finally:
                        cpu.hook_del(handle)
                        cpu.ctl_flush_tb()
                    self.assertEqual((visits[tick][2], visits[tick][7]), (left, right))
                    self.assertLess(visits[tick-1][7], visits[tick-1][2])
                    self.assertEqual((rows[tick-1]["holding"], rows[tick]["holding"]), (0, 1))
                    self.assertEqual(rows[tick]["move"], 230)
                    self.assertEqual((rows[tick]["active"], rows[tick]["eligible"]), (1, 0))
                    if rival == "beowulf":
                        self.assertEqual(rows[tick+2]["p2_x"], 2232.349853515625)

    def test_izuna_body_edge(self):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_EBP

        class Linked(Exception):
            pass

        scene = self.game.collision
        cpu = getattr(scene.cpu, "cpu", scene.cpu)
        for rival, edge, threshold in (("valentine", 2211, 700), ("filia", 2227, 650)):
            for gap in (780, 700, 650):
                with self.subTest(rival=rival, gap=gap):
                    case = trial("valentine", rival, 0, True)
                    case["gap"] = gap
                    case["frames"] = case["frames"][:33]
                    case["frames"][6][0] = 145
                    rows, boxes, captures = [], [], []

                    def observe(raw, address, size, extra):
                        bp = raw.reg_read(UC_X86_REG_EBP)
                        if len(rows) == 31:
                            boxes.append(struct.unpack("<8i", raw.mem_read(bp-0xfc, 32)))

                    def on_capture(source, victim, hits, side):
                        self.assertEqual((side, source.current), (0, 188))
                        self.assertEqual(adapter._pointer(source, 0x338), victim.actor)
                        self.assertEqual(adapter._pointer(victim, 0x334), source.actor)
                        captures.append(len(rows))
                        # End the contact-only control before helper transfer.
                        raise Linked

                    cpu.ctl_flush_tb()
                    handle = cpu.hook_add(UC_HOOK_CODE, observe, begin=0x49E6F3, end=0x49E6F3)
                    try:
                        with patch.object(scene, "capture", on_capture):
                            rows.extend(self.game.run_case(case))
                    except Linked:
                        pass
                    finally:
                        cpu.hook_del(handle)
                        cpu.ctl_flush_tb()
                    self.assertEqual((boxes[0][2], boxes[0][7]), (edge+gap-780, 2132))
                    self.assertEqual(captures, [31] if gap <= threshold else [])
                    if not captures:
                        self.assertEqual((rows[31]["move"], rows[31]["record"]), (188, 3))
                        self.assertEqual((rows[31]["holding"], rows[32]["holding"]), (0, 0))

    def test_beowulf_ground_stagger(self):
        scene = self.game.collision
        create = scene.participants
        for rival, loop in (("beowulf", 463), ("filia", 317)):
            with self.subTest(rival=rival):
                case = trial("beowulf", rival, 0, True)
                case["gap"] = 95
                case["frames"] = [[0, 0] for _ in range(38)]
                case["frames"][4][0] = 512
                rows, writes = [], []

                def participants(*args):
                    pair = create(*args)
                    victim = pair[1]
                    dispatch = victim.dispatch

                    def record(script):
                        old = victim.slot(0x9f)
                        dispatch(script)
                        if len(rows) == 24 and victim.slot(0x9f) != old:
                            writes.append((victim.move["name"], victim.slot(0x9f),
                                           victim.slot(0x5d), victim.slot(5)))

                    victim.dispatch = record
                    return pair

                with patch.object(scene, "participants", participants):
                    rows.extend(self.game.run_case(case))
                self.assertEqual(writes, [("s.Hit", 0.3400000035762787, 11, 1),
                                          ("Hit_Stagger_Loop", 0, 11, 1)])
                for i, row in enumerate(rows[24:37]):
                    self.assertEqual((row["p2_move"], row["p2_record"], row["p2_vy"]), (loop, 1, 0))
                    self.assertEqual(row["p2_stop"], 12-i)
                self.assertEqual(rows[37]["p2_x"], rows[36]["p2_x"]+12)

    def test_tackle_integer_crossing(self):
        for rival, stand, turn in (("beowulf", 21, 25), ("filia", 20, 24)):
            with self.subTest(rival=rival):
                case = trial("beowulf", rival, 0, True)
                case["frames"] = [[key, 0] for key in [0]*4 + [256]*90 + [260, 262, 2] + [0]*52]
                rows = list(self.game.run_case(case))
                self.assertGreater(rows[146]["x"], rows[146]["p2_x"])
                self.assertEqual(int(rows[146]["x"]), int(rows[146]["p2_x"]))
                self.assertEqual((rows[147]["p2_move"], rows[147]["p2_facing"]), (stand, 0))
                self.assertEqual((rows[148]["p2_move"], rows[148]["p2_facing"]), (turn, 1))

    def test_release_visit(self):
        for side in (0, 1):
            case = trial("umbrella", "filia" if side else "umbrella", side, not side)
            case["frames"] = case["frames"][:63]
            with self.subTest(side=side):
                self.check_visit(case, side, 62)

    def check_visit(self, case, side, tick):
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EDI,
                                       UC_X86_REG_EDX, UC_X86_REG_EIP, UC_X86_REG_ESP)
        scene, native = self.game.collision, self.game.native
        cpu, bp = native.cpu, native.stack
        raw = getattr(cpu, "cpu", cpu)
        original = scene.participants
        points, snapshots, rows = [], [], []

        def snapshot():
            return [bytes(cpu.mem_read(p.actor, 0x400)) for p in points]

        def participants(*args):
            points[:] = original(*args)
            victim = points[1-side]
            advance = victim.advance

            def sample(keys):
                if len(rows) == tick:
                    self.assertFalse(points[side].holding)
                    self.assertEqual((points[side].current, victim.slot(0x34)), (144, 0))
                    snapshots.append(snapshot())
                return advance(keys)

            victim.advance = sample
            return tuple(points)

        with patch.object(scene, "participants", participants):
            for row in self.game.run_case(case):
                rows.append(row)
                if len(rows) == tick:
                    self.assertTrue(points[side].holding)
                    snapshots.append(snapshot())
        self.assertEqual(len(snapshots), 2)
        owner, victim = points[side], points[1-side]
        calls = []

        def restore(bodies):
            for point, body in zip(points, bodies, strict=True):
                cpu.mem_write(point.actor, body)

        def action(uc, address, size, _):
            sp = uc.reg_read(UC_X86_REG_ESP)
            actor, = struct.unpack("<I", uc.mem_read(sp, 4))
            calls.append((address, actor))
            if actor == owner.actor:
                # Replay the measured unlink. The original scene then
                # chooses which actor to visit and runs its input scan.
                restore(snapshots[1])
                uc.reg_write(UC_X86_REG_ESP, sp + 20)
                uc.reg_write(UC_X86_REG_EIP, address + size)

        restore(snapshots[0])
        actors = native.entity + 0x82000
        previous = bytes(cpu.mem_read(0xc6e0f8, 8))
        native.put(actors, "II", points[0].actor, points[1].actor)
        native.put(0xc6e0f8, "II", actors, actors+8)
        cpu.mem_write(bp-0x500, bytes(0x500))
        cpu.mem_write(bp-0xb4, bytes(victim.neutral * 2))
        cpu.reg_write(UC_X86_REG_EBP, bp)
        cpu.reg_write(UC_X86_REG_ESP, bp-0x400)
        cpu.reg_write(UC_X86_REG_ECX, actors)
        cpu.reg_write(UC_X86_REG_EDX, 0)
        cpu.reg_write(UC_X86_REG_EDI, owner.viewport.base)
        native.put(bp-0x178, "I", owner.viewport.base)
        raw.ctl_flush_tb()
        hooks = [raw.hook_add(UC_HOOK_CODE, action, begin=pc, end=pc) for pc in (0x58c103, 0x58c1a8)]
        try:
            native.run(0x58c040, 0x49876d)
        finally:
            for hook in hooks:
                raw.hook_del(hook)
            cpu.mem_write(0xc6e0f8, previous)
            native.put(0, "I", 0)
            raw.ctl_flush_tb()
        self.assertEqual(calls, [(0x58c103, owner.actor), (0x58c1a8 if side else 0x58c103, victim.actor)])
        self.assertEqual(cpu.reg_read(UC_X86_REG_EDI), victim.actor)
        self.assertEqual(victim.slot(0x0a), 0)
        self.assertEqual(victim.slot(0x34), 0)


if __name__ == "__main__":
    SpecialCapture.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
