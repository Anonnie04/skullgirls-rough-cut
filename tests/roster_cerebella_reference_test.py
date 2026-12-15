"""Original-only guard, contact and child request in the Cerebella Showstopper diagnostic."""

from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from filia_reference import _Throw, _Viewport
from roster_anchors import configure as anchors
from roster_predicates import configure as predicates
from roster_reference import RosterReference


class ChildRequested(Exception):
    """Stop before any part of the child's own timeline runs."""


class CerebellaSuperThrow(unittest.TestCase):
    args, _ = options([])

    def setUp(self):
        args = self.args
        self.game = RosterReference(args.exe, args.dump, args.data, args.modules)
        anchors(self.game)
        predicates(self.game)
        self.table = self.game.table("cerebella")
        self.scene = self.game.collision
        self.scene.sides = self.table, self.table
        self.scene.meter = (500, 500)

    def test_guard_signal(self):
        # Decode the source byte, run the frame's threat publication
        # and then the other actor's slot-8 update in the original image.
        from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_EDX
        n, cpu = self.game.native, self.game.native.cpu
        n.set_floor(145)
        source, target = self.scene.participants(self.game, True, 450, 100)
        address = n.entity + 0x82000
        n.put(source.actor + 0x2D4, "I", source.actor)
        n.put(target.actor + 0x2D8, "I", source.actor)
        for move, expected in ((98, (8, 128, 1)), (218, (0, 0, 0))):
            frames = self.table.moves[move]["frames"]
            for flag in {p["serialized_flags"] for f in frames for p in [f, *f["variants"]]}:
                cpu.reg_write(UC_X86_REG_ESP, n.stack - 0x400)
                cpu.reg_write(UC_X86_REG_EDI, address)
                n.put(n.stack - 0x400 + 0x13, "B", flag >> 16)
                n.put(address + 0x1B, "BB", 0, 0)
                n.run(0x44E3B7, 0x44E408)
                marker = cpu.mem_read(address + 0x1B, 1)[0]
                cpu.reg_write(UC_X86_REG_ESI, source.actor)
                cpu.reg_write(UC_X86_REG_EDX, address)
                n.put(source.actor + 0x366, "B", 0)
                n.run(0x49AC68, 0x49AC8D)
                threat = cpu.mem_read(source.actor + 0x366, 1)[0]
                cpu.reg_write(UC_X86_REG_EDI, target.actor)
                n.run(0x498333, 0x498355)
                self.assertEqual((marker & 8, threat, target.slot(8)), expected, (move, hex(flag)))

    def test_right_held_during_super(self):
        from unicorn.x86_const import UC_X86_REG_EDI
        scene, native = self.scene, self.game.native
        # The shared camera constructor expects the normal 64-unit floor.
        # Keep the diagnostic's 145-unit floor for both live actors and
        # translate the camera proxies to exactly the same world height.
        native.set_floor(64)
        view = _Viewport(SimpleNamespace(native=native))
        native.set_floor(145)
        native.put(native.entity + 0x6010, "ii", 1700, 900)
        native.put(0xC5EFE4, "I", 0)
        place = view.actor
        create = scene.participants
        contact = scene.native_contact
        rows, requests, contacts = [], [], []

        def actor(address, side, x, height, right, box):
            place(address, side, x, height + 145 - 64, right, box)

        def participants(*args):
            source, target = create(*args)
            # The Windows effect regression directly enters move 218.
            source.current = 218
            source.move = self.table.moves[218]
            source.set(0x27, 218)
            native.put(source.actor + 0x2EC, "I", self.table.prepare(218))
            record = source.apply_record

            def observe(index):
                if source.current == 219:
                    native.cpu.reg_write(UC_X86_REG_EDI, source.actor)
                    native.run(0x498423, 0x498456)
                data = source.move["frames"][index]
                for spawn in data["spawns"]:
                    if spawn["child"] == 7:
                        requests.append((len(rows), source.current, index))
                        raise ChildRequested
                record(index)

            source.apply_record = observe
            return source, target

        def overlap(source, target):
            attack, = scene.world(source, 0)
            top, bottom, left, right = attack
            count = sum(top >= b and bottom <= t and right >= l and left <= r
                        for t, b, l, r in scene.world(target, 1))
            contacts.append((len(rows), source.pose, target.pose, attack, count,
                             source.x, target.x, contact(source, target)))
            return contacts[-1][-1]

        view.actor = actor
        scene.participants = participants
        scene.native_contact = overlap
        scene.capture = lambda source, target, hits, side: _Throw(scene, source, target, hits, side)
        with patch("filia_reference._Viewport", return_value=view), self.assertRaises(ChildRequested):
            rows.extend(scene.replay(self.game, [0] * 300, [2] * 300, True, 450, 100))
        self.assertEqual([r["p2_x"] - r["x"] for r in rows[:5]], [128.5, 143, 150.5, 155, 158.5])
        self.assertTrue(all(r["p2_move"] == 29 for r in rows[:45]))
        self.assertEqual(contacts, [(45, 786, 70, (325, 139, 516, 814), 14, 428, 586.5, "capture")])
        self.assertEqual((rows[45]["move"], rows[45]["holding"]), (219, 1))
        self.assertEqual(requests, [(275, 223, 5)])


if __name__ == "__main__":
    CerebellaSuperThrow.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])
