"""Replay reserve role-dependent commands, signed crossings and summoned heads."""

from copy import copy
from pathlib import Path
import struct
from types import SimpleNamespace

from filia_reference import UnsupportedTransition, _Trial
import roster_incoming_gap
import roster_reserve as base
import roster_reserve_recovery as recovery
from roster_reserve_tools import parser, verify

LABEL = "reserve command state"
TARGETS = {
    "valentine": {200: "s.AlphaBlade_H"},
    "robofortune": {164: "s.Laser_H", 174: "s.HeadControl_H_Assist"},
}


def cases(binary, data, name):
    if name in TARGETS:
        for case in base.cases(binary, data, name):
            if case["probe"] == "named" and case["target"] in TARGETS[name]:
                yield case


def _signed_gap(oracle, reserve, target):
    # Reuse the installed point-body pair computation on the grounded
    # dispatcher. The copied scene has no live contact pass to change.
    if not hasattr(oracle, "_reserve_gap"):
        scene = copy(oracle.collision)
        scene.participants = lambda a, b: (a, b)
        settings = roster_incoming_gap.install(
            SimpleNamespace(collision=scene, native=oracle.native), scoped=True)
        settings["publish"] = True
        oracle._reserve_gap = scene.participants
    oracle._reserve_gap(reserve, target)


def _heads(owner):
    # The original 0049A320 spawns the assist counter and each head.
    # A live Head_Spawn decrements the carrier's free slot count (09:6A).
    def frame(record, *, variant=False):
        for request in record["spawns"]:
            if request["child"] not in (73, 2):
                raise UnsupportedTransition("unverified reserve head emitter")
            child = owner.spawn_objects.spawn(owner, request)
            owner.children.append((child.child, child.x))
        _Trial.apply_frame(owner, dict(record, spawns=[]), variant=variant)

    owner.apply_frame = frame


def measure(oracle, case, result):
    name, entry = case["character"], case["target"]
    if case["probe"] != "named" or entry not in TARGETS.get(name, {}):
        raise ValueError("Expected a supported grounded reserve command")
    recovery._configure(oracle)
    actor, source, _, target = recovery._actors(oracle, case)
    if actor.tables.moves[entry]["name"] != TARGETS[name][entry]:
        raise ValueError("Unexpected assist destination")
    if name == "valentine":
        _signed_gap(oracle, actor, target)
    drone = name == "robofortune" and entry == 174
    if drone:
        _heads(actor)
        result["head_slots"] = []
    result["moves"] = []
    moves = result["moves"]
    for tick in range(480):
        actor.path.clear()
        actor.children.clear()
        if actor.slot(0x34):
            raise UnsupportedTransition("unexpected freeze during isolated reserve action")
        row = actor.advance(0)
        if not tick:
            result["dispatch"] = actor.path.copy()
            latch, = struct.unpack("<i", oracle.native.cpu.mem_read(actor.actor + 0x354, 4))
            if actor.path[:3] != [source, source, entry] or latch < 3:
                result["unreached"] = "original did not select configured action"
                return
            result["role"] = actor.slot(0x1b)
        if actor.move["name"] in base.DEPARTURE:
            result["departure"] = actor.move["name"]
            return
        if actor.slot(0x1b):
            raise UnsupportedTransition("unexpected point role on active reserve")
        if not moves or actor.current != moves[-1][1]:
            moves.append([tick, actor.current])
        if name == "valentine" and actor.current in roster_incoming_gap.CROSSINGS[name]:
            result.setdefault("crossing", []).append([tick, actor.slot(0x14)])
        if drone:
            manager = actor.spawn_objects
            before = actor.slot(0x6a)
            manager.advance()
            after = actor.slot(0x6a)
            if before != after:
                result["head_slots"].append([tick, before, after])
            if any(child.hit and child.eligible() for child in manager.live):
                raise UnsupportedTransition("unverified reserve head contact")
        row.update(tick=tick, selected=result["dispatch"][2], children=len(actor.children),
                   child_x=actor.children[0][1] if actor.children else 0)
        result["frames"].append({k: row[k] for k in base.FIELDS["named"]})
    raise UnsupportedTransition("action did not finish in observation window")


if __name__ == "__main__":
    args = parser(__doc__, "roster-reserve-commands").parse_args()
    if args.character and not set(args.character) <= TARGETS.keys():
        raise ValueError("Only Valentine and Robo-Fortune have measured reserve commands")
    args.character = args.character or list(TARGETS)
    files = [Path(__file__), Path(recovery.__file__), Path(roster_incoming_gap.__file__),
             *recovery.paths(recovery.SOURCES + recovery.EXTRA)]
    raise SystemExit(verify(args, LABEL, files, cases, measure, base.host, restore=True))
