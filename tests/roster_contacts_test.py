"""Original-only strike conditions, contact requests and explicit limits."""

from copy import deepcopy
import importlib
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from filia_reference import UnsupportedTransition
from roster_fast import FastRosterReference
from roster_reference import RosterReference
import roster_contacts as contacts


def mirror(name, masks, gap=95, guard=0):
    return dict(character=name, opponent=name, player=1, facing_right=True, gap=gap,
                frames=[(mask, guard if tick >= 4 else 0) for tick, mask in enumerate(masks)])


def low(name, key, **kwargs):
    return mirror(name, [0] * 4 + [4 | key] + [4] * 25, **kwargs)


class OriginalContacts(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        cls.settings = args.exe, args.dump, args.data, args.modules
        cls.game = RosterReference(*cls.settings)
        contacts.configure(cls.game)

    def replay(self, case, stop=None):
        """Read the original comparison returns separately from the fixture's outcome."""
        from unicorn import UC_HOOK_CODE
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_EDX, UC_X86_REG_EBP

        cpu = self.game.native.cpu
        rows, tests, requests, children = [], [], [], []

        def observe(raw, address, size, data):
            if address == 0x4a11c1:
                descriptor = raw.reg_read(UC_X86_REG_EDX)
                child, = struct.unpack("<h", raw.mem_read(descriptor + 10, 2))
                children.append((len(rows), child))
            elif address == 0x4a120a:
                target, = struct.unpack("<I", raw.mem_read(raw.reg_read(UC_X86_REG_EBP) + 8, 4))
                slots = struct.unpack("<2f", raw.mem_read(target + 0x68, 8))
                requests.append((len(rows), raw.reg_read(UC_X86_REG_EAX) & 255, slots))
            else:
                tests.append((len(rows), raw.reg_read(UC_X86_REG_EAX) & 255))

        handles = [cpu.hook_add(UC_HOOK_CODE, observe, begin=pc, end=pc)
                   for pc in (0x49ee7d, 0x4a11c1, 0x4a120a)]
        try:
            if stop is None:
                rows.extend(self.game.run_case(case))
                self.assertEqual(len(rows), len(case["frames"]))
            else:
                with self.assertRaisesRegex(UnsupportedTransition, stop):
                    rows.extend(self.game.run_case(case))
        finally:
            for handle in handles:
                cpu.hook_del(handle)
        return rows, tests, children, requests

    def test_beowulf_two_conditions(self):
        case = low("beowulf", 256)
        rows, tests, _, _ = self.replay(case)
        self.assertEqual(tests, [(18, 1)])
        self.assertEqual((rows[18]["hits"], rows[18]["p2_life"]), (1, 15075))
        # The second comparison reads the recipient's slot 90. Only this
        # diagnostic overrides its value immediately before the original call.
        ordinary = self.game.collision.native_contact

        def set_recipient_slot(source, target):
            target.set(0x90, 1)
            return ordinary(source, target)

        with patch.object(self.game.collision, "native_contact", set_recipient_slot):
            misses, tests, _, _ = self.replay(case)
        self.assertEqual(tests, [(18, 0), (19, 0)])
        self.assertEqual((misses[-1]["hits"], misses[-1]["p2_life"]), (0, 15500))
        self.assertEqual(self.replay(case)[0], rows)

    def test_air_grab_rejection(self):
        case = mirror("bigband", [0] * 4 + [1] * 36 + [258] + [0] * 30, gap=780)
        rows, tests, _, _ = self.replay(case)
        self.assertEqual(tests, [(57, 0), (58, 0)])
        self.assertEqual(rows[57]["move"], 194)
        self.assertFalse(any(r["hits"] or r["blocked"] or r["holding"] for r in rows))

    def test_palette_request_and_block(self):
        rows, _, children, requests = self.replay(low("robofortune", 64))
        self.assertEqual(children, [(24, 72)])
        self.assertEqual(requests, [(24, 1, (0, 1))])
        self.assertEqual((rows[24]["hits"], rows[24]["p2_life"]), (1, 14600))
        rows, _, children, requests = self.replay(low("robofortune", 64, guard=6))
        self.assertEqual(children, [(24, 72)])
        self.assertEqual(requests, [])
        self.assertEqual((rows[24]["blocked"], rows[24]["p2_life"]), (1, 15500))

    def test_palette_audit_fails_closed(self):
        table = self.game.table("robofortune")
        child = table.fighter["children"][72]
        self.assertTrue(contacts._local_palette(child, table.boxes))
        for slot in (0x40, 0x42):
            changed = deepcopy(child)
            changed["moves"][0]["script"][0][-1] = [129, slot]
            self.assertFalse(contacts._local_palette(changed, table.boxes))
        changed = deepcopy(child)
        changed["moves"][0]["script"][0][2][0] = 4
        self.assertFalse(contacts._local_palette(changed, table.boxes))
        with patch.object(contacts, "_local_palette", return_value=False):
            self.replay(low("robofortune", 64), "tick 24, robofortune post-contact child 72")

    def test_unsupported_children_and_clear_miss(self):
        blocked, _, _, requests = self.replay(low("bigband", 64, guard=6))
        self.assertEqual(blocked[24]["blocked"], 1)
        self.assertFalse(requests)
        for name, child, tick in (("bigband", 27, 24), ("squigly", 89, 22)):
            with self.subTest(name=name):
                rows, _, _, requests = self.replay(low(name, 64), f"tick {tick}, {name} post-contact child {child}")
                self.assertEqual(len(rows), tick)
                self.assertEqual(requests, [(tick, 1, (0, 1))])
                rows, _, _, requests = self.replay(low(name, 64, gap=1300))
                self.assertFalse(requests)
                self.assertEqual((rows[-1]["hits"], rows[-1]["blocked"]), (0, 0))

    def test_capture_still_needs_owner(self):
        case = mirror("umbrella", [0] * 4 + [512] + [0] * 32)
        rows, tests, _, _ = self.replay(case, "tick 36, capture in s[.]HK_Loop")
        self.assertEqual(tests, [(36, 1)])
        self.assertEqual(len(rows), 36)

    def test_cache_scope_and_other_strikes(self):
        # Use separate workers. Unicorn can retain pre-hook translations
        # if a new hook is installed after a previous ordinary strike.
        baseline_game = FastRosterReference(*self.settings)
        case = low("beowulf", 256)
        with self.assertRaises(UnsupportedTransition) as stop:
            list(baseline_game.run_case(case))
        self.assertTrue(contacts.affects(case, [], str(stop.exception)))
        self.assertFalse(contacts.affects(case, [], None))
        self.assertFalse(contacts.affects(case, [], "tick 18, simultaneous strikes"))
        self.assertFalse(contacts.affects(dict(case, character="annie"), [], str(stop.exception)))
        jab = mirror("beowulf", [0] * 4 + [16] + [0] * 17)
        baseline = list(baseline_game.run_case(jab))
        fast = FastRosterReference(*self.settings)
        contacts.configure(fast)
        for stream in (case, low("robofortune", 64), low("bigband", 64, guard=6)):
            self.assertEqual(list(fast.run_case(stream)), self.replay(stream)[0])
        self.assertEqual(list(fast.run_case(jab)), baseline)


class FollowupContacts(unittest.TestCase):
    """The first entity extension exposed these later point descriptors."""

    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        cls.game = cls.new_worker()

    @classmethod
    def new_worker(cls):
        args = cls.args
        game = FastRosterReference(args.exe, args.dump, args.data, args.modules)
        runner = importlib.import_module("compare-roster")
        runner.configure(game)
        runner.extensions.configure(game)
        return game

    def check_stream(self, name, move, command, length, first_tick, stop=None):
        masks = [0] * 4 + command
        case = mirror(name, masks + [0] * (length - len(masks)), gap=780)
        reason = f"tick {first_tick}, conditional or capture descriptor in move {move}"
        self.assertTrue(contacts.affects(case, [], reason))
        # Keep the descriptor live while observing the move that owns the
        # actual collision scan. Several of these moves inherit the hit.
        scene = self.game.collision
        ordinary = scene.native_contact
        rows, entries = [], []

        def observe(source, target):
            if source.current == move and (source.hit["hit_flags"] & 4 or
                                            source.hit["child_on_hit"] != -2):
                entries.append(len(rows))
            return ordinary(source, target)

        with patch.object(scene, "native_contact", observe):
            if stop is None:
                rows.extend(self.game.run_case(case))
                self.assertEqual(len(rows), length)
            else:
                tick, detail = stop
                with self.assertRaises(UnsupportedTransition) as exc:
                    rows.extend(self.game.run_case(case))
                self.assertEqual(str(exc.exception), f"tick {tick}, {detail}")
                self.assertEqual(len(rows), tick)
        self.assertTrue(entries)
        self.assertEqual(entries[0], first_tick)
        self.assertEqual(rows[first_tick]["move"], move)
        self.assertFalse(any(r["hits"] or r["blocked"] or r["holding"] for r in rows))

    def test_annie_north_knuckle(self):
        self.check_stream("annie", 207, [4, 5, 33], 162, 26)
        self.check_stream("annie", 207, [4, 5, 65], 162, 32,
                          (42, "annie post-contact child 35 in move 207"))

    def test_umbrella_hungern_rush(self):
        self.check_stream("umbrella", 210, [4] * 36 + [72], 196, 53)

    def test_eliza_sekhmet_super(self):
        self.check_stream("eliza", 243, [4, 6, 50], 317, 94,
                          (104, "capture in s.Sek_SuperLunge"))

    def test_eliza_aerial_summon_misses(self):
        for key, move, first, scans, cost_tick, life, y in (
                (33, 231, 54, 3, 33, 15094, 253.08334350585938),
                (65, 238, 37, 2, 31, 15138, 310.5833435058594)):
            with self.subTest(move=move):
                case = mirror("eliza", [0] * 4 + [8] * 4 + [0] * 4 + [4, 5, key] + [0] * 155, gap=780)
                reason = f"tick {first}, conditional or capture descriptor in move {move}"
                self.assertTrue(contacts.affects(case, [], reason))
                with patch.object(contacts, "_eliza_disjoint", wraps=contacts._eliza_disjoint) as check:
                    rows = list(self.game.run_case(case))
                    self.assertEqual(check.call_count, scans)
                self.assertEqual(len(rows), 170)
                self.assertEqual(rows[first]["move"], move)
                self.assertEqual((rows[cost_tick]["life"], rows[cost_tick]["y"]), (life, y))
                self.assertFalse(any(r["hits"] or r["blocked"] or r["holding"] for r in rows))

    def test_eliza_aerial_summon_overlap_stops_before_reaction(self):
        scene = self.game.collision
        world = scene.world

        def hide_rectangles(point, group):
            # Hide only the independent precheck. The original still sees
            # the untouched geometry that native_contact packs separately.
            return [] if group in (0, 1) else world(point, group)

        for key, move, first in ((33, 231, 54), (65, 238, 37)):
            with self.subTest(move=move):
                case = mirror("eliza", [0] * 4 + [8] * 4 + [0] * 4 + [4, 5, key] + [0] * 45, gap=530)
                with self.assertRaisesRegex(UnsupportedTransition, f"tick {first}, Sekhmet blood contact in move {move}"):
                    list(self.game.run_case(case))
                with patch.object(scene, "world", hide_rectangles):
                    with self.assertRaisesRegex(UnsupportedTransition, f"tick {first}, Sekhmet contact needs last-contact state"):
                        list(self.game.run_case(case))

    def test_marie_twirl(self):
        self.check_stream("marie", 158, [4, 5, 65], 162, 28)

    def test_beowulf_heavenly_buster(self):
        self.check_stream("beowulf", 238, [4, 5, 385], 317, 68)

    def test_bigband_sound_stun_birth(self):
        from unicorn import UC_HOOK_CODE

        # Register the RNG hook before any other emitter could translate
        # the generator entry point in this Unicorn worker.
        game = self.new_worker()
        cpu = getattr(game.native.cpu, "cpu", game.native.cpu)
        draws, rows = [], []

        def draw(raw, address, size, data):
            draws.append((len(rows), struct.unpack("<I", raw.mem_read(0xc5efe4, 4))[0]))

        # Observe the original generator directly. The incoming effect and
        # all its descendants draw during the same contact tick.
        handle = cpu.hook_add(UC_HOOK_CODE, draw, begin=0x48be70, end=0x48be70)
        try:
            punch = low("bigband", 64)
            pedal = mirror("bigband", [0] * 4 + [4, 5, 129] + [0] * 25, gap=780)
            pedal.update(player=2, facing_right=False, opponent="filia",
                         frames=[(b, a) for a, b in pedal["frames"]])
            for case, index, count, position, seed in (
                    (punch, 27, 26, (1680, 235), 2207819405),
                    (pedal, 29, 18, (2182, 105), 3397090333)):
                with self.subTest(child=index):
                    draws.clear()
                    rows.clear()
                    stream = game.run_case(case)
                    for _ in range(25):
                        rows.append(next(stream))
                    manager = next(m for m in game.paired_children if m.side == case["player"] - 1)
                    self.assertEqual(manager.created, [index] + [27] * (count - 1))
                    root = manager.children[0]
                    self.assertEqual((root.x, root.y), position)
                    self.assertEqual([c.slot(168) for c in manager.children], list(range(count, 0, -1)))
                    self.assertEqual([tick for tick, _ in draws], [24] * (count * 2))
                    self.assertEqual(draws[0][1], 1)
                    rows.extend(stream)
                    self.assertEqual(len(rows), len(case["frames"]))
                    self.assertEqual(len(draws), count * 2)
                    self.assertEqual(struct.unpack("<I", cpu.mem_read(0xc5efe4, 4))[0], seed)
        finally:
            cpu.hook_del(handle)

    def test_bigband_controls_and_descendant_guard(self):
        for case in (low("bigband", 64, guard=6), low("bigband", 64, gap=1300)):
            rows = list(self.game.run_case(case))
            self.assertEqual(rows[-1]["hits"], 0)
            self.assertFalse(any(m.created for m in self.game.paired_children))
        source = self.game.paired_children[0].owner
        self.assertTrue(contacts._sound_stun(source, 29))
        self.assertFalse(contacts._sound_stun(source, 63))
        # Reject a write through the spawner even in the last record of a
        # recursive descendant. An ordinary visual audit is insufficient.
        deck = list(source.fighter["children"])
        deck[27] = deepcopy(deck[27])
        deck[27]["moves"][0]["frames"][-1]["script"][0][4] = [145, 64]
        with patch.dict(source.fighter, children=deck):
            self.assertFalse(contacts._sound_stun(source, 29))
            with self.assertRaisesRegex(UnsupportedTransition, "bigband post-contact child 27"):
                list(self.game.run_case(low("bigband", 64)))


if __name__ == "__main__":
    OriginalContacts.args, remaining = options(sys.argv[1:])
    FollowupContacts.args = OriginalContacts.args
    unittest.main(argv=[sys.argv[0], *remaining])
