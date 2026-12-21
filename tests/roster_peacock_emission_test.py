"""Check the independent taunted volley, birth branch and first Lenny velocity."""

from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
import peacock_weight as weight
import peacock_supers as supers


def selected(case):
    return case.side == 0 and case.right and case.foe == "filia"


class Emission(unittest.TestCase):
    args, _ = options([])

    def oracle(self, reference):
        a = self.args
        return reference(a.exe, a.dump, a.data, a.modules)

    def test_weight_emits_before_aim_and_delay_change(self):
        game = self.oracle(weight.WeightReference)
        case, = (c for c in weight.probes() if selected(c) and c.label == "weight")
        controls = []
        emit = weight.WeightShot.emit

        def observe(source, request):
            if request["child"] == 39:
                controls.append((source.slot(0xAE), source.slot(0xAF)))
            emit(source, request)

        with patch.object(weight.WeightShot, "emit", observe):
            rows = list(game.trial(case))
        self.assertEqual([delay for _, delay in controls], list(range(0, 56, 7)))
        self.assertTrue(all(a[0] == -b[0] for a, b in zip(controls, controls[1:])))
        volley = [e for e in rows[414][1] if e["child"] == 39]
        self.assertEqual([e["x"] for e in volley], [1933, 2217, 1928, 2167, 1969, 2264, 1947, 2234])
        self.assertEqual((volley[0]["move"], volley[0]["vy"]), (1, -44.5))
        self.assertEqual(rows[-1][0]["hits"], 6)

    def test_factory_deferral_and_flash_motion(self):
        game = self.oracle(supers.SuperReference)
        from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_EBP

        advance = supers.SuperShot.advance_bike
        deferred, gravity = set(), []
        first = {}

        def observe(child, viewport):
            n, cpu = child.native, child.native.cpu
            raw = getattr(cpu, "cpu", cpu)
            if child.fresh and not child.slot(0x3A) and child.child not in deferred:
                # 0049A5CE normally stops at 0049A60D. Flush translated
                # blocks when splitting the next branch at 0049A630.
                state = raw.context_save()
                try:
                    raw.ctl_flush_tb()
                    cpu.reg_write(UC_X86_REG_ESI, child.actor)
                    n.run(0x49A60D, 0x49A630)
                    deferred.add(child.child)
                finally:
                    raw.context_restore(state)
                    raw.ctl_flush_tb()
            if child.fresh and child.child == 52:
                self.assertTrue(child.parent.masked)
                self.assertEqual(cpu.mem_read(child.actor + 0x340, 1)[0], 0)
                record = child.run_record

                def marker(index):
                    record(index)
                    if child.slot(0x3A) or gravity:
                        return
                    # Exercise the final record's complete timer and motion
                    # path with the live child, then undo this observation.
                    saved = raw.context_save()
                    snapshot = bytes(raw.mem_read(child.actor, 0x400))
                    try:
                        raw.ctl_flush_tb()
                        cpu.reg_write(UC_X86_REG_ESI, child.actor)
                        cpu.reg_write(UC_X86_REG_EBP, n.stack)
                        cpu.reg_write(UC_X86_REG_ESP, n.stack - 0xC00)
                        n.run(0x49B8EF, 0x49BB7D)
                        gravity.append(child.slot(0x9F))
                    finally:
                        raw.context_restore(saved)
                        raw.mem_write(child.actor, snapshot)
                        raw.ctl_flush_tb()

                with patch.object(child, "run_record", marker):
                    return advance(child, viewport)
            return advance(child, viewport)

        with patch.object(supers.SuperShot, "advance_bike", observe):
            for case in supers.trials():
                if not selected(case):
                    continue
                for tick, (_, objects) in enumerate(game.trial(case)):
                    for obj in objects:
                        first.setdefault(obj["child"], (tick, obj["record"], obj["vy"]))
        self.assertEqual(deferred, {19, 48, 50, 51, 54, 55, 57})
        for child, tick in {19: 32, 48: 88, 50: 156, 51: 159, 54: 41, 55: 41, 57: 225}.items():
            self.assertEqual(first[child][:2], (tick, 0), child)
        self.assertEqual(gravity, [-2.3333332538604736])
        self.assertEqual(first[52], (84, 2, gravity[0]))


if __name__ == "__main__":
    Emission.args, remaining = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *remaining])

