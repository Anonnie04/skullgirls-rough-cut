"""Measure Gregor into each reserve super in both player assignments and facings.

The two launch viewport edges are environmental inputs from the hidden entry
record, as for Filia. No camera equivalence is inferred from these controls.
"""

from pathlib import Path
import struct
from copy import copy
from functools import partial

from filia_inventory import B, D, F, U, IDLE, KK, mirror
from filia_reference import UnsupportedTransition
from original_sequels import original_leap
from original_floor import bits
import roster_categories
import roster_spawn_scene as children
from filia_reference import _Trial, _Viewport
from roster_reference import _RosterPoint
from roster_inventory import load_table
from roster_reserve_tools import command, parser, runner, verify
from roster_scenarios import _stream
from roster_team import Reserve

LEAP = 0x68000000


# Every prepared bit comes from an actual assignment. The stance grants
# are tick overrides. Painwheel's flag 17 has no verified producer here.
SETUP = {
    ("eliza", 605): (((189, 19, 23),),),
    ("valentine", 547): tuple(((m, 24, k),) for m, k in zip((183, 184, 185), (23, 24, 25))),
    ("squigly", 587): (((281, 12, 30), (222, None, 15)), ((281, 12, 30), (170, None, 16))),
}


def requests(binary, data, trials, restore=False):
    prepared = any(c.get("flags") for c in trials)
    if prepared and any(not c.get("flags") for c in trials):
        for group in (False, True):
            yield from requests(binary, data, [c for c in trials if bool(c.get("flags")) == group], restore)
        return
    lines = [" ".join(map(str, [c["id"], c["character"], c["player"] - 1, int(c["right"]),
                                 *( [c["flags"]] if prepared else [] ), len(c["keys"]), *c["keys"]])) for c in trials]
    mode = "--roster-sequels" + ("-prepared" if prepared else "") + ("-restore" if restore else "")
    for c, line in zip(trials, command(binary, data, mode, lines), strict=True):
        ident, *values = line.split()
        if ident != c["id"] or not values:
            raise ValueError("Unexpected DHC row")
        if values[0] == "failed":
            yield c, " ".join(values[1:])
        elif len(values) != 91:
            raise ValueError(f"Unexpected DHC sample count in {ident}")
        else:
            yield c, list(map(float, values))


def cases(binary, data, character, *, prepared=False, spaced_commands=False):
    moves = load_table(character, binary.with_name("skullgirls-foit-dump" + runner.EXT), data)["moves"]
    source = next(m for m in moves if m["name"] == "Offscreen_Idle_Loop")
    paths = {}
    for entry in source["transitions"]:
        move = moves[entry["target"]]
        label = move["name"]
        if not label.startswith("DHC") or not label[3:].isdigit():
            continue
        tests = entry["condition"]["steps"][0]["tests"]
        rotation = any(test[2] == [1, 0x23] for test in tests)
        keys = _stream(entry["condition"])
        if spaced_commands and (character, move['index']) in (('bigband', 531), ('squigly', 587)):
            # Their long super motions overlap the four-frame kara-assist
            # chords. Release opposite button families outside that window;
            # the full original selector must still accept the super.
            expanded, previous_buttons, previous_tick = [], 0, -100
            for mask in keys:
                buttons = mask & 0x3f0
                opposite = ((buttons & 0x70 and previous_buttons & 0x380) or
                            (buttons & 0x380 and previous_buttons & 0x70))
                if opposite:
                    expanded.extend([0] * max(0, 5 - (len(expanded) - previous_tick)))
                expanded.append(mask)
                if buttons:
                    previous_buttons, previous_tick = buttons, len(expanded) - 1
            keys = expanded
        if rotation:
            keys = [F, D, B, U | keys[-1]]
        paths.setdefault(move["index"], ([*IDLE, *keys], rotation))
    trials = []
    for target, (keys, rotation) in paths.items():
        for side in (1, 2):
            for right in (True, False):
                ident = f"{character}.p{side}.dhc-{target}.{'r' if right else 'l'}"
                setups = SETUP.get((character, target), ())
                negative = bool(setups or (character, target) == ("painwheel", 535))
                case = dict(id=ident, character=character, player=side, right=right,
                            target=target, source=source["index"], rotation=rotation,
                            negative=negative, keys=keys if right else [mirror(k) for k in keys])
                trials.append(case)
                if prepared:
                    for records in setups:
                        flags = sum(1 << bit for _, _, bit in records)
                        trials.append(dict(case, id=ident + f".bits-{flags}", negative=False,
                                           flags=flags, writers=records))
    for case, row in requests(binary, data, trials):
        if not isinstance(row, str):
            case["view"] = list(struct.unpack("<2f", struct.pack("<2f", *row[3:5])))
        yield case


def gregor(oracle, c):
    """Original Filia point through flash exit and the penultimate command input."""
    keys, right, side = c["keys"], c["right"], c["player"]-1
    if not hasattr(oracle, "origins"):
        oracle.origins = {}
        oracle.native.cpu.mem_map(LEAP, 0x8000)
    key = (side, right, tuple(keys[:-1]))
    if key in oracle.origins:
        return oracle.origins[key]
    scene = oracle.collision
    scene.sides = (oracle.table("filia"),) * 2
    scene.meter = (500, 500)
    active = [0, D, D | B, B | KK]
    active = (active if right else [mirror(i) for i in active]) + [0] * 190
    neutral = [0] * len(active)
    px = 1200 if right else 2550
    x = px if not side else px + (1300 if right else -1300)
    feed = (neutral, active) if side else (active, neutral)
    ordinary = scene.participants
    actors = []

    def participants(*args):
        actors.extend(ordinary(*args))
        return tuple(actors)

    scene.participants = participants
    flashed, handoff = False, None
    try:
        for row in oracle.run(feed[0], right=right != bool(side), x=x, gap=1300, p2_inputs=feed[1]):
            actor = actors[side]
            t = row["tick"]
            if oracle.native.cpu.mem_read(actor.actor + 0x33F, 1)[0]:
                flashed = True
            elif flashed and handoff is None:
                if actor.slot(0x48) != 1 or actor.slot(0x42) != 400:
                    raise UnsupportedTransition("missing original Gregor cancel window")
                active[t+1:t+1+len(keys)] = keys
                handoff = t + len(keys) - 1
            if t == handoff:
                if actor.slot(0x48) != 1 or row["hits"] or row["p2_hits"]:
                    raise UnsupportedTransition("original no longer in unopposed Gregor")
                state = {i: actor.slot(i) for i in (0x06, 0x0A, 0x42, 0x48, 0x86, 0x87, 0x89)}
                oracle.origins[key] = actor.x, t, state
                return oracle.origins[key]
    finally:
        scene.participants = ordinary
    raise UnsupportedTransition("no Gregor handoff")


class _Incoming(Reserve):
    """The startup record may create an actor before spending meter."""

    def apply_frame(self, frame, *, variant=False):
        for request in frame["spawns"]:
            if request["child"] != 0xffff:
                self.spawn_objects.spawn(self, request)
            elif request["script"]:
                raise UnsupportedTransition("scripted shared effect during reserve super")
        _Trial.apply_frame(self, dict(frame, spawns=[]), variant=variant)


def prepare(oracle, actor, c):
    for move, record, bit in c.get("writers", ()):
        definition = actor.tables.moves[move]
        f = definition["tick"]["frame"] if record is None else definition["frames"][record]
        writers = [e for e in f["script"] if e == [1, False, [0, bits(1)], [0, 0], [32, bits(bit)]]]
        if len(writers) != 1:
            raise UnsupportedTransition("unverified prepared command bit")
        actor.dispatch(writers)
    flags, = struct.unpack("<I", oracle.native.cpu.mem_read(actor.actor + 0x2c4, 4))
    if flags & c.get("flags", 0) != c.get("flags", 0):
        raise UnsupportedTransition("failed to restore prepared flags")


def rotate(actor):
    # 004A3810 consumes the live history and updates signed slot 0x23.
    from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
    n = actor.native
    n.put(n.stack, "II", n.stop, 1)
    n.cpu.reg_write(UC_X86_REG_ECX, actor.actor)
    n.cpu.reg_write(UC_X86_REG_ESP, n.stack)
    n.run(0x4A3810, n.stop)


def startup(oracle, c, x, chosen, target, result):
    """Follow the original end branch and entry records through the first debit."""
    n, table = oracle.native, oracle.table(c["character"])
    ids = {m["name"]: m["index"] for m in table.moves}
    table.supported = set(table.supported) | {m["index"] for m in table.moves if m["name"].startswith("DHC")}
    point = _Incoming(n, table, c["right"], x, 780, 400)
    other = copy(n)
    other.entity += 0x40000
    dummy = _RosterPoint(other, oracle.table("filia"), not c["right"], point.enemy_x, 780, 500)
    dummy.set(0x19, 3 - c["player"])
    point.configure(0, False, ids["DHC_EndBranch"], c["player"])
    n.put(point.actor + 0x2D8, "I", dummy.actor)
    n.put(dummy.actor + 0x2D8, "I", point.actor)
    point.set(0x42, 400)
    point.set(0x47, 1)
    point.set(0x86, 2)
    point.paired = False
    point.viewport = dummy.viewport = _Viewport(point)
    pair = (point, dummy) if c["player"] == 1 else (dummy, point)
    point.viewport.pair(*pair, True)
    if not hasattr(oracle, "leap_children"):
        oracle.leap_children = {}
        n.cpu.mem_map(children.BASE, children.entities.STRIDE * 2 * children.LIMIT)
        n.cpu.mem_map(roster_categories.BASE, roster_categories.SIZE)
    if c["character"] in ("annie", "marie"):
        data, root, size = roster_categories._registry({point.actor: table.definitions})
        n.cpu.mem_write(roster_categories.BASE, data)
        n.put(0xC60314, "II", root, size)
        point.dispatch = partial(roster_categories._dispatch, point)
    n.put(0xC5EFE4, "I", 1)
    objects = point.spawn_objects = children._Objects(oracle.collision, pair, c["player"] - 1,
                                                      oracle.leap_children, {"seeded"})
    prepare(oracle, point, c)
    point.dispatch(table.moves[chosen]["frames"][0]["script"])
    for tick in range(100):
        point.path.clear()
        point.advance(0)
        if not tick:
            visible = point.current
            result["path"] = point.path.copy()
            if ids[table.moves[chosen]["name"] + "_ToSuper"] not in point.path or target not in point.path:
                raise UnsupportedTransition("unexpected DHC end branch")
        if point.slot(0x42) < 400:
            return visible, point.slot(0x42), tick
        objects.advance()
        if any(h.hit and h.pose > 1 and h.eligible() for h in objects.live):
            raise UnsupportedTransition("active child before super debit")
    raise UnsupportedTransition("no reserve debit within 100 ticks")


def measure(oracle, c, result):
    table = oracle.table(c["character"])
    moves, n = table.moves, oracle.native
    right = c["right"]
    origin, before, state = gregor(oracle, c)
    result["gregor_tick"] = before
    result["origin"] = origin
    table.supported = set(table.supported) | {c["source"]}
    reserve = Reserve(n, table, right, origin, 780, state[0x42])
    reserve.configure(1, False, c["source"], c["player"])
    for i, v in state.items():
        n.put(reserve.point + 4*i, "f", v)
    n.put(reserve.actor + 0x2000 + 0x64, "f", 3 - c["player"])
    reserve.set(0x87, 0)
    prepare(oracle, reserve, c)
    if c["rotation"]:
        n.put(reserve.actor + 0x343, "b", -1)
    chosen = None
    for tick, mask in enumerate(c["keys"]):
        reserve.sample(mask)
        if c["rotation"]:
            rotate(reserve)
        for edge in moves[c["source"]]["transitions"]:
            label = moves[edge["target"]]["name"]
            if label.startswith("DHC") and label[3:].isdigit() and reserve.matches(edge["condition"]):
                chosen = edge["target"]
                break
        if chosen is not None:
            break
    result.update(command=chosen, command_tick=tick)
    if c["negative"]:
        result["control"] = "unprepared"
        result["frames"].append(dict(tick=tick, accepted=int(chosen is not None)))
        if chosen is not None:
            result["unreached"] = "unexpected original activation on unprepared control"
        return
    if chosen is None or chosen != c["target"] or tick != len(c["keys"]) - 1:
        result["unreached"] = "no timely native command"
        return
    by_name = {m["name"]: m for m in moves}
    branch = by_name[moves[chosen]["name"] + "_ToSuper"]["successor"]
    result["branch"] = branch
    if "view" not in c:
        raise UnsupportedTransition("no launch environment")
    low, high = c["view"]
    if not 0 <= low < high <= 3750:
        raise ValueError("Invalid launch viewport")
    n.cpu.mem_write(LEAP, bytes(0x8000))
    trajectory = original_leap(n.cpu, LEAP, n.stack, n.stop, by_name["DHC_Leap_Prep"],
                               by_name["DHC_Leap_Loop"], table.fighter["initial"][0x36],
                               origin, low, high, right)
    for t, (x, y, vx, vy) in enumerate(trajectory):
        frame = dict(tick=t, x=x, y=y, vx=vx, vy=vy)
        if t == 0:
            frame.update(origin=origin, meter=state[0x42], branch=branch, low=low, high=high)
        result["frames"].append(frame)
    if len(result["frames"]) != 21:
        raise ValueError("Incomplete original leap")
    try:
        visible, meter, debit_tick = startup(oracle, c, result["frames"][-1]["x"], chosen, branch, result)
    except UnsupportedTransition:
        # The final comparison row also requires the observed super and meter.
        result["frames"].pop()
        raise
    result["debit_tick"] = debit_tick
    result["frames"][-1].update(startup=visible, remaining=meter)


def host(binary, data, trials, restore=False):
    out = {}
    for c, row in requests(binary, data, trials, restore):
        if c["negative"] and (not isinstance(row, str) or row == "missed handoff"):
            out[c["id"]] = [dict(tick=len(c["keys"])-1, accepted=int(not isinstance(row, str)))]
            continue
        if isinstance(row, str):
            out[c["id"]] = row
            continue
        origin, meter, branch, low, high, *samples, startup_move, remaining = row
        frames = [dict(tick=i, x=x, y=y, vx=vx, vy=vy)
                  for i, (x, y, vx, vy) in enumerate(zip(*[iter(samples)]*4, strict=True))]
        frames[0].update(origin=origin, meter=meter, branch=branch, low=low, high=high)
        frames[-1].update(startup=startup_move, remaining=remaining)
        out[c["id"]] = frames
    return out


if __name__ == "__main__":
    cli = parser(__doc__, "roster-sequels")
    cli.add_argument("--prepared", action="store_true", help="Add charged or taunt-enabled reserve controls")
    args = cli.parse_args()
    files = [Path(__file__), Path(__file__).with_name("roster_scenarios.py"),
             *(Path(__file__).with_name(f + ".py") for f in ("roster_inventory", "roster_categories",
             "roster_spawn_scene", "roster_animation_flags", "roster_entities"))]
    raise SystemExit(verify(args, "Gregor reserve supers", files, partial(cases, prepared=args.prepared),
                            measure, host, restore=True))

