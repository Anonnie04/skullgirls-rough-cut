"""Focused x86 reserve probes and strict result-classification checks."""

from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from filia_original import options
from roster_fast import FastRosterReference
from roster_reserve_tools import compare
import roster_reserve
import roster_sequels
import roster_tag
import roster_team
from filia_reference import _Trial
from filia_team import TeamActions


class ResultChecks(unittest.TestCase):
    def test_no_unobserved_pass(self):
        case = {"id": "trial"}
        row = {"tick": 0, "x": 1.0}

        def status(expected, host, restored, **metadata):
            return compare(case, dict(frames=expected, **metadata), host, restored)["status"]

        self.assertEqual(status([row], [row], [row]), "matched")
        self.assertEqual(status([], [], []), "unreached")
        self.assertEqual(status([row], [row], [row], unreached="strike whiff"), "unreached")
        self.assertEqual(status([row], [row], [row], reason="stopped"), "unsupported")
        self.assertEqual(status([row], "failed", []), "error")
        self.assertEqual(status([row], [row], [dict(row, x=0)]), "different")
        self.assertEqual(status([row], [], []), "different")
        other = dict(row, x=1.0000001192092896)
        self.assertEqual(status([row], [other], [other], reason="later stop"), "different")

    def test_prepared_does_not_replace_neutral(self):
        case = dict(player=2, right=False, character="eliza", keys=[4, 5, 385])
        plain = dict(case, id="plain", negative=True)
        loaded = dict(case, id="charged", flags=1 << 23, negative=False)
        calls = []

        def probe(binary, data, mode, lines):
            calls.append((mode, lines))
            return [lines[0].split()[0] + " failed missed handoff"]

        with patch.object(roster_sequels, "command", probe):
            host = roster_sequels.host(None, None, [loaded, plain], restore=True)
        self.assertEqual(calls, [
            ("--roster-sequels-restore", ["plain eliza 1 0 3 4 5 385"]),
            ("--roster-sequels-prepared-restore", ["charged eliza 1 0 8388608 3 4 5 385"])])
        self.assertEqual(host["plain"], [dict(tick=2, accepted=0)])
        self.assertEqual(host["charged"], "missed handoff")


class ReserveChecks(unittest.TestCase):
    args, _ = options([])

    @classmethod
    def setUpClass(cls):
        args = cls.args
        cls.game = FastRosterReference(args.exe, args.dump, args.data, args.modules)
        cls.game.native.set_floor(64)

    def test_umbrella_offscreen_tier(self):
        # Use the installed initial values before any point-only Stand
        # setup. A reserve on its first call has not visited move 20.
        class Fresh(TeamActions, _Trial):
            pass

        root, n = self.game.table("umbrella"), self.game.native
        names = {m["name"]: m["index"] for m in root.moves}
        allowed = {"Offscreen_Idle", "Offscreen_Idle_Start", "Offscreen_Idle_Loop",
                   "Possibly_Called_A1_SameTime", "Possibly_Called_A1",
                   "Offscreen_Idle_Exit_Called", "Assist_Called"}
        root.supported = set(root.supported) | {names[k] for k in allowed}
        for side in (1, 2):
            for right in (False, True):
                c = next(c for c in roster_team.selectors("umbrella")
                         if c["player"] == side and c["right"] == right
                         and c["action"] == "assist" and c["slot"] == 1)
                with self.subTest(player=side, right=right):
                    actor = Fresh(n, root, root.fighter, right, 1500 if right else 2250, 780, True)
                    self.assertEqual(actor.slot(0x68), 0)
                    actor.configure(1, False, names["Offscreen_Idle"], side)
                    n.put(actor.actor+0x2000+0x64, "f", 3-side)
                    for tick, keys in enumerate([0]*8 + c["keys"]):
                        actor.path.clear()
                        actor.begin()
                        actor.sample(keys)
                        actor.animate()
                        self.assertEqual(actor.slot(0x68), 0)
                        self.assertNotIn(names["CreatePersistentObjects"], actor.path)
                        if actor.current == names["Assist_Called"]:
                            break
                    self.assertEqual((tick, actor.current), (12, names["Assist_Called"]))

    def test_tag_clocks(self):
        probes = list(roster_tag.cases(None, None, "parasoul"))
        self.assertEqual({(x["player"], x["right"], x["slot"]) for x in probes},
                         {(p, r, s) for p in (1, 2) for r in (True, False) for s in (1, 2)})
        for c in probes:
            with self.subTest(case=c["id"]):
                result = dict(frames=[])
                roster_tag.measure(self.game, c, result)
                frames = result["frames"]
                self.assertEqual(len(frames), 34)
                self.assertEqual(result["path"], [c["branch"], c["branch"] + "_ForReal"])
                self.assertEqual([row["pose"] for row in frames[:5]], [2, 150, 151, 151, 156])
                self.assertEqual(frames[21]["pose"], 181)
                self.assertEqual(frames[21]["tick"], 25)
                self.assertEqual({row["slot"] for row in frames}, {c["slot"]})

    def test_tag_flags(self):
        # Check actual assignments on the outgoing actor, then on a
        # separately initialized reserve. This is not a full team swap.
        for (slug, _), variants in roster_sequels.SETUP.items():
            table = self.game.table(slug)
            ids = {m["name"]: m["index"] for m in table.moves}
            table.supported = range(len(table.moves))
            for writers in variants:
                flags = sum(1 << bit for _, _, bit in writers)
                for role in ("Stand", "Offscreen_Idle"):
                    with self.subTest(actor=slug, writers=writers, role=role):
                        point = roster_tag._Outgoing(self.game.native, table, True, 1500, 780, 500)
                        point.configure(int(role != "Stand"), False, ids[role], 1)
                        roster_sequels.prepare(self.game, point, dict(flags=flags, writers=writers))
                        if role == "Stand":
                            other = roster_tag.copy(point)
                            other.actor, other.x, other.right = point.actor + 0x2000, point.enemy_x, False
                            view = roster_tag._Viewport(point)
                            for tick in range(38):
                                view.pair(point, other, tick == 0)
                                point.advance(288 if tick == 4 else 0)
                            self.assertIn(ids["TagOut1_ForReal"], point.path)
                        else:
                            point.advance(0)
                            self.assertEqual(point.current, ids["Offscreen_Idle_Loop"])
                        mask, = struct.unpack("<I", point.native.cpu.mem_read(point.actor + 0x2c4, 4))
                        self.assertEqual(mask & flags, flags)

    def test_throw_landing(self):
        # 0049FF3B writes 5E on the reserve's first contact. The floor
        # marker lengthens two recovery records with that bit still set.
        from unicorn import UC_HOOK_MEM_WRITE
        from unicorn.x86_const import UC_X86_REG_EIP, UC_X86_REG_EBP
        # Reserve contact and sequel setup own independent scene arenas.
        a = self.args
        game = FastRosterReference(a.exe, a.dump, a.data, a.modules)
        n = game.native
        n.set_floor(64)
        cpu = n.cpu.cpu
        target = n.entity + 0x4a000
        writes = []

        def trace(raw, access, address, size, value, data):
            if size == 4 and value == 0x3f800000:
                bp = raw.reg_read(UC_X86_REG_EBP)
                caller, = struct.unpack("<I", raw.mem_read(bp + 4, 4))
                writes.append((len(result["frames"]), raw.reg_read(UC_X86_REG_EIP), caller))

        for player, right in ((1, True), (2, False)):
            case = dict(character="parasoul", opponent="parasoul", player=player,
                        right=right, ordinal=68, target=161, probe="throw", gap=95,
                        behind=725, defense=-1, intent="grab")
            with self.subTest(player=player):
                result = dict(frames=[])
                writes.clear()
                hook = cpu.hook_add(UC_HOOK_MEM_WRITE, trace, begin=target+0x178, end=target+0x17b)
                cpu.ctl_flush_tb()
                try:
                    roster_reserve.measure(game, case, result)
                finally:
                    cpu.hook_del(hook)
                    cpu.ctl_flush_tb()
                rows = result["frames"]
                self.assertNotIn("unreached", result)
                self.assertEqual(writes, [(7, 0x49198d, 0x49ff40)])
                self.assertEqual((rows[7]["holding"], rows[7]["hits"]), (1, 1))
                self.assertEqual([r["p2_pose"] for r in rows[102:]], [811]*5 + [812]*4)

    def test_sequel_uses_source_position(self):
        for right, origin in ((True, 1470.5), (False, 2278.5)):
            c = dict(character="parasoul", player=1, right=right,
                     keys=[0, 0, 0, 0, 4, 6, 50] if right else [0, 0, 0, 0, 4, 5, 49],
                     rotation=False, negative=False, target=525, source=513, view=[1000., 2750.])
            result = dict(frames=[])
            roster_sequels.measure(self.game, c, result)
            self.assertEqual((result["origin"], result["command_tick"]), (origin, 6))
            self.assertEqual(result["branch"], 220)
            self.assertEqual(len(result["frames"]), 21)
            self.assertEqual(result["frames"][0]["meter"], 400)
            self.assertEqual(result["frames"][-1]["remaining"], 300)


if __name__ == "__main__":
    ReserveChecks.args, rest = options(sys.argv[1:])
    unittest.main(argv=[sys.argv[0], *rest])
