"""Independent checks on the Stunt Double switch and its immediate rescan."""

from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from roster_fast import FastRosterReference
from roster_team import selectors
import roster_stunts as stunts


class _Selected(Exception):
    """Stop inside the original stage as soon as the entry record is chosen."""


class StuntDouble(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        a = cls.args
        cls.game = FastRosterReference(a.exe, a.dump, a.data, a.modules)
        cls.game.native.set_floor(64)

    def cases(self, meter, opponent):
        for c in selectors("parasoul"):
            if c["action"] == "stunt":
                # Fixed hidden edges, independent of the host. Shift them
                # in the opposite direction for the left-facing fixture.
                left = 1248 if c["right"] else 1222
                yield dict(c, meter=meter, opponent=opponent, ordinals=[36, 46],
                           keys=c["keys"] + ([0]*53 if meter >= 100 else []),
                           view=[left, left+1280])

    def test_counter_entry(self):
        for meter, opponent in ((99, "filia"), (100, "parasoul"), (500, "filia")):
            for c in self.cases(meter, opponent):
                with self.subTest(case=c["id"], meter=meter):
                    result = {"frames": []}
                    stunts.measure(self.game, c, result)
                    self.assertNotIn("unreached", result)
                    rows, slot = result["frames"], c["slot"]
                    if meter < 100:
                        self.assertEqual(len(rows), 7)
                        self.assertFalse(result["selected"])
                        self.assertTrue(all((q["slot"], q["active"], q["meter"]) == (0, 0, 99)
                                            for q in rows))
                        continue
                    self.assertEqual(result["selected"], [[4, slot]])
                    self.assertEqual(result["debit"], [4, meter-100])
                    self.assertEqual(result["handoff"], 19)
                    self.assertEqual(result["switch_path"], [523, 532, 532, 532, 533])
                    self.assertTrue(all(q["active"] == 0 and q["slot"] == slot for q in rows[4:19]))
                    self.assertTrue(all(q["active"] == slot for q in rows[19:]))
                    self.assertEqual(rows[21]["y"], 2000)
                    self.assertEqual(rows[22]["y"], 0)
                    self.assertEqual(rows[24]["y"], 316.6666564941406)
                    self.assertEqual(rows[44]["y"], 7.62939453125e-06)
                    self.assertEqual(rows[45]["move"], 534)
                    self.assertEqual([q["move"] for q in rows[46:48]], [536, 536])
                    self.assertEqual(result["branch"][:5], [531, 524, 504, 504, 209+slot])
                    self.assertEqual((rows[-1]["tick"], rows[-1]["move"], rows[-1]["meter"]),
                                     (48, 209+slot, meter-100+2.5))

    def test_stage_selects_same_tick(self):
        from unicorn.x86_const import UC_X86_REG_EBX, UC_X86_REG_ECX, UC_X86_REG_ESI
        # The regular measurement follows the switch by applying the
        # next record using the actor's existing input sample. Independently
        # visit that selector through 005a6e98, before returning to the stage.
        ordinary = stunts._Stunt.advance
        for c in self.cases(500, "filia"):
            result = {"frames": []}

            def advance(actor, keys):
                if keys is not None:
                    return ordinary(actor, keys)
                self.assertEqual(len(result["frames"]), 19)
                self.assertEqual(actor.current, 523)
                self.assertEqual((actor.slot(0x1b), actor.slot(0x42)), (1, 400))
                n = actor.native
                raw = n.cpu.cpu
                saved = raw.context_save()
                base = actor.viewport.base
                offset = (c["player"]-1)*3 + c["slot"]
                old = bytes(n.cpu.mem_read(base + 0x1d4 + 4*offset, 4))
                n.put(base + 0x1d4 + 4*offset, "I", actor.actor)
                try:
                    n.cpu.reg_write(UC_X86_REG_EBX, base)
                    n.cpu.reg_write(UC_X86_REG_ESI, offset)
                    n.cpu.reg_write(UC_X86_REG_ECX, actor.actor)
                    n.run(0x5a6e98, 0x49a1ec)
                    definition, = struct.unpack("<I", n.cpu.mem_read(actor.actor + 0x2ec, 4))
                    cursor = struct.unpack("<ii", n.cpu.mem_read(actor.actor + 0x3a4, 8))
                    self.assertEqual((actor.tables.indices[definition], cursor), (532, (0, 1)))
                finally:
                    n.cpu.mem_write(base + 0x1d4 + 4*offset, old)
                    n.put(0, "I", 0)
                    raw.context_restore(saved)
                    # This independent stage run crossed the 00498b19
                    # boundary used by the next split actor update.
                    raw.ctl_flush_tb()
                raise _Selected

            with self.subTest(case=c["id"]), patch.object(stunts._Stunt, "advance", advance):
                with self.assertRaises(_Selected):
                    stunts.measure(self.game, c, result)


if __name__ == "__main__":
    StuntDouble.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
