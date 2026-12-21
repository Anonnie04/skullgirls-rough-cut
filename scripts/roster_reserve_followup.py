"""Measure Dahlia's delayed reserve pause and Eliza's return to her anchor."""

from contextlib import contextmanager
from functools import partial
from pathlib import Path
import struct

from filia_reference import UnsupportedTransition, _Trial
import roster_reserve as base
import roster_reserve_recovery as recovery
import roster_reserve_camera as camera
import roster_reserve_order as order
from roster_reserve_tools import parser, verify
from roster_visuals import _disjoint

ENTRIES = {"blackdahlia": {134, 135}, "eliza": {188, 204, 205, 206}}


def cases(binary, data, name):
    for c in base.cases(binary, data, name):
        probe = "throw" if name == "blackdahlia" else "named"
        if c["probe"] == probe and c["target"] in ENTRIES[name]:
            yield c


@contextmanager
def release_registry():
    """Extend the isolated, single-worker camera runner for this process only."""
    previous = order.OWNERS
    order.OWNERS = dict(previous, blackdahlia=140)
    try:
        yield
    finally:
        order.OWNERS = previous


def _emit(owner, frame, *, variant=False):
    for request in frame["spawns"]:
        index = request["child"]
        if index == 0xffff:
            # Taunt's shared effect only assigns zero to its own slot
            # 39. There is no operand read, random draw or write to the
            # parent, and it is not an emission from the character table.
            if (owner.current != 189 or request["flags"] != 2 or
                    request["script"] != [[1, False, [0, 0], [0, 0], [1, 0x39]]]):
                raise UnsupportedTransition("unrecognized shared taunt effect")
            continue
        # Stand may re-create local visual objects during the final
        # immediate return. Run those initializers before testing exit.
        if index not in (41, 42, 44) and not (owner.current == 21 and 0 <= index <= 6):
            raise UnsupportedTransition(f"unrecognized Eliza emission {index}")
        child = owner.spawn_objects.spawn(owner, request)
        owner.children.append((index, child.x))
    _Trial.apply_frame(owner, dict(frame, spawns=[]), variant=variant)


def anchor(oracle, case, result):
    recovery._configure(oracle)
    owner, start, _, target = recovery._actors(oracle, case)
    # The anchor return can turn away from the opposing point. Use
    # the paired native motion routine and its real viewport. The signed
    # forward-distance guard for isolated whiffs cannot model this turn.
    owner.native = oracle.native
    owner.apply_frame = partial(_emit, owner)
    manager = owner.spawn_objects
    moves = result["moves"] = []
    for tick in range(480):
        owner.path.clear()
        owner.children.clear()
        row = owner.advance(0)
        if not tick:
            route = result["dispatch"] = owner.path.copy()
            latch, = struct.unpack("<i", oracle.native.cpu.mem_read(owner.actor + 0x354, 4))
            if route[:3] != [start, start, case["target"]] or latch < 3:
                result["unreached"] = "original did not select configured action"
                return
        if owner.move["name"] in base.DEPARTURE:
            result.update(departure=owner.move["name"], created=manager.created.copy(),
                          actor_updates=manager.updates)
            if case["target"] != 188 and (42 not in manager.created or
                                            not any(move == 214 for _, move in moves)):
                result["unreached"] = "missing physical anchor or return"
            return
        if not moves or owner.current != moves[-1][1]:
            moves.append([tick, owner.current])
        manager.advance()
        for child in manager.live:
            if (not child.paused and child.hit and child.pose > 1 and child.eligible()
                    and not _disjoint(oracle.collision, child, target)):
                raise UnsupportedTransition(f"Eliza child {child.child} overlaps isolated dummy")
        row.update(tick=tick, selected=result["dispatch"][2], children=len(owner.children),
                   child_x=owner.children[0][1] if owner.children else 0)
        result["frames"].append({k: row[k] for k in base.FIELDS["named"]})
    raise UnsupportedTransition("action did not finish in observation window")


def measure(oracle, case, result):
    if case["target"] not in ENTRIES.get(case["character"], ()):
        raise ValueError("Unexpected follow-up action")
    if case["character"] == "blackdahlia" and case["probe"] == "throw":
        with release_registry():
            camera.measure(oracle, case, result)
    elif case["character"] == "eliza" and case["probe"] == "named":
        anchor(oracle, case, result)
    else:
        raise ValueError("Unexpected follow-up probe")


if __name__ == "__main__":
    args = parser(__doc__, "roster-reserve-followup").parse_args()
    if args.character and not set(args.character) <= ENTRIES.keys():
        raise ValueError("Only Black Dahlia and Eliza use these follow-ups")
    args.character = args.character or list(ENTRIES)
    files = [Path(__file__), Path(order.__file__), Path(camera.__file__), Path(recovery.__file__),
             *recovery.paths(recovery.SOURCES + recovery.EXTRA)]
    raise SystemExit(verify(args, "reserve throw and anchor follow-up", files, cases, measure,
                           base.host, restore=True))
