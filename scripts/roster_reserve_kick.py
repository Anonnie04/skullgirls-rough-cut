"""Measure Marie's reserve heavy kick through first contact with an active point."""

from pathlib import Path
import struct

from filia_reference import UnsupportedTransition
import roster_reserve as base
import roster_reserve_recovery as recovery
from roster_reserve_tools import parser, verify
from roster_spawn_scene import _Contacts, _Request


def cases(binary, data, name):
    for case in base.cases(binary, data, name):
        if case["character"] == "marie" and case["probe"] == "strike" and case["target"] == 117:
            yield case


class _Kick(_Contacts):
    recipient = None

    def prepare(self, source, target, hit):
        if source.current != 117 or not hasattr(source, "spawn_objects") or source.spawn_objects.name != "marie":
            return super().prepare(source, target, hit)
        # The ordinary scene adapter only permits disjoint boxes for this
        # variant. In this paired fixture the victim is an active point and
        # the last-contact relationship is installed by the native dispatcher.
        tests, emission = hit["scripts"][2:4]
        if (hit["child_on_hit"] != -2 or hit["hit_flags"] != 7 or emission
                or not tests or not all(op == 33 and comparison and left == [1, 0x27]
                                         and other == [0, 0] and right[0] == 36
                                         for op, comparison, left, other, right in tests)
                or source.slot(0x1B) or target.slot(0x1B) != 1):
            raise UnsupportedTransition("unsupported Marie reserve descriptor or participant")
        self.recipient = source, target
        # roster_contacts packs each predicate into the original linked
        # descriptor before 0049e470. No child is emitted by the hit.
        return _Request(source.spawn_objects, source, target, -2)


def measure(oracle, case, result):
    recovery._configure(oracle)
    scene = oracle.collision
    original = scene._spawn_contacts
    kick = _Kick(original.previous)
    scene._spawn_contacts = kick
    try:
        recovery._run(oracle, case, result)
        if not kick.recipient or not result["frames"]:
            raise UnsupportedTransition("missing original reserve descriptor")
        row = result["frames"][-1]
        if row["hits"] + row["blocked"] != 1:
            raise UnsupportedTransition("missing original active point contact")
        source, target = kick.recipient
        # The recipient's 81:34 write needs a real hit source, even for
        # a reserve whose lead is a different actor.
        read = oracle.native.cpu.mem_read
        enemy, = struct.unpack("<I", read(source.actor + 0x2D8, 4))
        lead, _, last = struct.unpack("<3I", read(target.actor + 0x2D8, 12))
        # The active point remains the victim's opponent at +2d8.
        # Only its last-contact pointer at +2e0 selects the reserve.
        if enemy != target.actor or not lead or lead == source.actor or last != source.actor:
            raise UnsupportedTransition("invalid Marie reserve contact recipient")
        result["linked_contact"] = row["tick"]
    finally:
        scene._spawn_contacts = original


if __name__ == "__main__":
    cli = parser(__doc__, "roster-reserve-kick")
    args = cli.parse_args()
    if args.character and args.character != ["marie"]:
        cli.error("Only the Marie reserve kick is measured")
    args.character = ["marie"]
    files = [Path(__file__), Path(recovery.__file__), *recovery.paths(recovery.SOURCES + recovery.EXTRA)]
    raise SystemExit(verify(args, "reserve kick contact", files, cases, measure, base.host, restore=True))
