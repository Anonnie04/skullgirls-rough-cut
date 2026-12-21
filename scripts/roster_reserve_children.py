"""Measure immediate reserve emissions whose children can end the named action."""

from functools import partial
from pathlib import Path
import struct

from filia_reference import UnsupportedTransition, _Trial
import roster_reserve as base
import roster_reserve_recovery as recovery
from roster_reserve_tools import parser, verify
from roster_visuals import _disjoint

# Keyed by the actual installed entry move, including the assist starters
# that route to the Whip Stance attacks. The body manager runs descendants.
ENTRIES = {"squigly": {203, 188}, "marie": {165, 166, 167, 175, 176, 177}}
ROOTS = {"squigly": {51, 53}, "marie": {32, 35}}


def cases(binary, data, name, *, gap=None):
    for c in base.cases(binary, data, name):
        if c["probe"] != "named" or c["target"] not in ENTRIES[name]:
            continue
        if gap is not None:
            c = dict(c, gap=gap, id=c["id"].replace(".action-", f".far{gap}-action-"))
        yield c


def _emit(owner, frame, *, variant=False):
    for request in frame["spawns"]:
        if request["child"] not in ROOTS[owner.tables.arguments[2]]:
            raise UnsupportedTransition("unrecognized reserve root emission")
        body = owner.spawn_objects.spawn(owner, request)
        owner.children.append((body.child, body.x))
    _Trial.apply_frame(owner, dict(frame, spawns=[]), variant=variant)


def measure(oracle, c, result):
    if c["target"] not in ENTRIES.get(c["character"], ()) or c["probe"] != "named":
        raise ValueError("Expected a supported named action")
    recovery._configure(oracle)
    reserve, start, _, target = recovery._actors(oracle, c)
    # Supply separate CPU views to the moving children. The isolated
    # named camera clamp override would otherwise bind their step to
    # the root actor. Maintain the ordinary isolated distance guard.
    reserve.native = oracle.native
    reserve.paired = False
    reserve.apply_frame = partial(_emit, reserve)
    manager = reserve.spawn_objects
    result.update(moves=[], checked_attacks=0)
    moves = result["moves"]
    for tick in range(480):
        reserve.children.clear()
        reserve.path.clear()
        row = reserve.advance(0)
        if not tick:
            route = result["dispatch"] = reserve.path.copy()
            latch, = struct.unpack("<i", oracle.native.cpu.mem_read(reserve.actor + 0x354, 4))
            if route[:3] != [start, start, c["target"]] or latch < 3:
                result["unreached"] = "original did not select configured action"
                return
        if reserve.move["name"] in base.DEPARTURE:
            result.update(departure=reserve.move["name"], created=manager.created.copy(),
                          actor_updates=manager.updates)
            return
        if not moves or reserve.current != moves[-1][1]:
            moves.append([tick, reserve.current])
        # 0058C040 appends newly emitted actors to this traversal.
        # Writes to the parent are visible at its next scan.
        manager.advance()
        for actor in manager.live:
            if actor.paused or actor.connected or not actor.hit or actor.pose <= 1 or not actor.eligible():
                continue
            if not _disjoint(oracle.collision, actor, target):
                # The named dummy has collision geometry but no bound
                # contact callback. Do not infer a hit or discard one.
                raise UnsupportedTransition(f"child {actor.child} overlaps isolated dummy")
            result["checked_attacks"] += 1
        row.update(tick=tick, selected=result["dispatch"][2], children=len(reserve.children),
                   child_x=reserve.children[0][1] if reserve.children else 0)
        result["frames"].append({k: row[k] for k in base.FIELDS["named"]})
    raise UnsupportedTransition("action did not finish in observation window")


if __name__ == "__main__":
    cli = parser(__doc__, "roster-reserve-children")
    cli.add_argument("--gap", type=int, choices=range(1301, 2101), metavar="1301..2100",
                     help="Separate far-dummy control with its own case IDs")
    args = cli.parse_args()
    if args.character and not set(args.character) <= ENTRIES.keys():
        cli.error("Only Squigly and Marie have these measured child paths")
    args.character = args.character or list(ENTRIES)
    files = [Path(__file__), Path(recovery.__file__), *recovery.paths(recovery.SOURCES + recovery.EXTRA)]
    raise SystemExit(verify(args, "reserve action children", files, partial(cases, gap=args.gap),
                           measure, base.host, restore=True))
