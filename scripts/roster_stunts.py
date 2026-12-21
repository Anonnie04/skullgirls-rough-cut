"""Trace a blocked point's Stunt Double through the first incoming assist record."""

from copy import copy
from pathlib import Path
import struct

from filia_reference import _Trial, _Viewport, UnsupportedTransition
import roster_reserve as reserve
import roster_reserve_recovery as recovery
from roster_reserve_tools import command, parser, verify
from roster_reference import _RosterPoint
import roster_spawn_scene as children
from roster_team import Reserve, selectors

# Original Assist_Called_DoAction header ordinals for the first two
# practice choices. The host is given only physical inputs and meter.
ORDINALS = {
    "parasoul": (36, 46), "peacock": (50, 52), "umbrella": (26, 30),
    "cerebella": (22, 18), "squigly": (16, 20), "fukua": (12, 14),
    "double": (8, 10), "bigband": (14, 20), "eliza": (27, 29),
    "beowulf": (14, 16), "annie": (14, 16), "marie": (26, 28),
    "blackdahlia": (14, 16), "valentine": (6, 8), "painwheel": (8, 10),
    "robofortune": (8, 10), "msfortune": (8, 10),
}
FIELDS = ("tick", "slot", "active", "meter", "move", "pose", "x", "y", "vx", "vy", "facing")


def _requests(binary, data, trials, restore=False):
    requests = []
    for c in trials:
        line = [c["id"], c["character"], c["opponent"], c["player"]-1, int(c["right"]),
                c["meter"], len(c["keys"]), *c["keys"]]
        requests.append(" ".join(map(str, line)))
    mode = "--roster-stunts" + ("-restore" if restore else "")
    out = {c["id"]: [] for c in trials}
    bounds = {}
    for line in command(binary, data, mode, requests):
        key, *tokens = line.split()
        rows = out[key]
        if tokens[0] == "failed" and rows == []:
            out[key] = " ".join(tokens[1:])
            continue
        if not isinstance(rows, list) or int(tokens[0]) != len(rows) or len(tokens) not in (4, 11, 13):
            raise ValueError(f"Unexpected Stunt Double row {line}")
        if len(tokens) == 13 and len(rows) == 23:
            # As in the DHC fixture, the viewport is a controlled input.
            # The bounds are sampled before Leap_Prep moves the entrant.
            view = struct.unpack("<2f", struct.pack("<2f", *map(float, tokens[-2:])))
            if not 0 <= view[0] < view[1] <= 3750:
                raise ValueError(f"Invalid launch edges for {key}")
            bounds[key] = list(view)
        values = list(map(float, tokens[:11]))
        if len(values) == 4:
            if values[2]:
                raise ValueError(f"Missing active character sample for {key}")
            values.extend([-1, 0, 0, 0, 0, 0, 0])
        rows.append(dict(zip(FIELDS, values, strict=True)))
    if not all(out.values()):
        raise ValueError("Missing Stunt Double trial")
    return out, bounds


def cases(binary, data, name):
    items = []
    for row in selectors(name):
        if row["action"] != "stunt":
            continue
        for opponent in (name, "filia"):
            for meter in (99, 100, 500):
                key = row["id"].replace(".p", f".vs-{opponent}.p", 1)
                items.append(dict(row, id=f"{key}.{meter}", opponent=opponent, meter=meter,
                                  ordinals=list(ORDINALS[name]),
                                  keys=row["keys"] + [0] * (0 if meter < 100 else 53)))
    _, bounds = _requests(binary, data, items)
    for c in items:
        if c["id"] in bounds:
            c["view"] = bounds[c["id"]]
        yield c


def host(binary, data, trials, restore=False):
    outputs, bounds = _requests(binary, data, trials, restore)
    for c in trials:
        if c.get("view") != bounds.get(c["id"]):
            outputs[c["id"]] = "launch environment changed"
    return outputs


def _read(native, address, fmt):
    return struct.unpack("<" + fmt, native.cpu.mem_read(address, struct.calcsize("<" + fmt)))[0]


def _switch(actor, enemy, player):
    """Run the active slot, opponent pointer and meter transfer on the pending 93."""
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBP, UC_X86_REG_ECX,
                                   UC_X86_REG_EDI, UC_X86_REG_ESP, UC_X86_REG_XMM5, UC_X86_REG_XMM7)
    n = actor.native
    base = actor.viewport.base
    original = bytes(n.cpu.mem_read(base + 0x17c, 0x180))
    offset = (player-1)*3
    members = [0]*6
    members[offset] = actor.point
    members[offset + actor.slot_number] = actor.actor
    members[3-offset] = enemy.actor
    # Publish the ordinary roster order and the one opposing actor that
    # targets the outgoing point. No allies can intercept this handoff.
    n.put(base + 0x17c, "II", enemy.actor, enemy.actor + 0x3ec)
    n.put(base + 0x19c, "6I", *range(6))
    n.put(base + 0x1d4, "6I", *members)
    n.cpu.reg_write(UC_X86_REG_EDI, base)
    n.cpu.reg_write(UC_X86_REG_ECX, actor.actor)
    n.cpu.reg_write(UC_X86_REG_EBP, n.stack)
    n.cpu.reg_write(UC_X86_REG_ESP, n.stack - 0x800)
    n.cpu.reg_write(UC_X86_REG_XMM5, 0)
    n.cpu.reg_write(UC_X86_REG_XMM7, 0x3f800000)
    try:
        # Follow the stage's call into 005a6a90. Stop before unrelated
        # logging, effect-map and audio work in the original executable.
        n.run(0x58d4fb, 0x5a6c9d)
        pick = _read(n, base + 0x19c + offset*4, "I")
        target = _read(n, enemy.actor + 0x2d8, "I")
        if (actor.slot(0x1b) != 1 or pick != offset + actor.slot_number or target != actor.actor
                or _read(n, actor.point + 0x6c, "f") or _read(n, actor.point + 0x108, "f")):
            raise UnsupportedTransition("unverified Stunt Double handoff")
    finally:
        n.cpu.mem_write(base + 0x17c, original)
        n.put(0, "I", 0)
    # Set the original team latch and consume the switch request.
    n.cpu.reg_write(UC_X86_REG_EAX, actor.actor)
    n.run(0x5a6e0d, 0x5a6e17)
    n.run(0x58d59b, 0x58d5a5)
    # 005a6e98 calls 004985c0/00498ae0 before returning to the stage.
    # Reuse the current history and run the next record on this tick.
    actor.advance(None)
    from unicorn.x86_const import UC_X86_REG_EDX
    n.cpu.reg_write(UC_X86_REG_EDX, actor.actor)
    n.run(0x58d43c, 0x58d443)
    return pick-offset


class _Stunt(Reserve):
    def apply_frame(self, frame, *, variant=False):
        if not variant and frame["sprites"][1] == 1:
            self.pose = 1
        for request in frame["spawns"]:
            if request["child"] != 0xffff:
                self.spawn_objects.spawn(self, request)
            elif request["script"]:
                raise UnsupportedTransition("scripted shared effect during AlphaCounter")
        _Trial.apply_frame(self, dict(frame, spawns=[]), variant=variant)


def _candidate(oracle, c, table, source, slot):
    n = oracle.native
    actor = _Stunt(n, table, c["right"], 1500 if c["right"] else 2250, 780, 500)
    actor.configure(slot, True, source, c["player"])
    n.put(actor.point + 0x108, "f", c["meter"])
    n.put(actor.actor + 0x2000 + 0x64, "f", 3 - c["player"])
    return actor


def measure(oracle, c, result):
    name, player = c["character"], c["player"]
    if c["opponent"] not in (name, "filia") or player not in (1, 2) or c["action"] != "stunt":
        raise ValueError("Invalid Stunt Double trial")
    table, n = oracle.table(name), oracle.native
    ids = {m["name"]: m["index"] for m in table.moves}
    table.supported = set(table.supported) | {v for k, v in ids.items() if k.startswith(
        ("AlphaCounter", "DHC", "Possibly_Called", "Offscreen_", "Assist_Called"))}
    source = ids["Offscreen_Idle_Loop"]
    selected = result["selected"] = []
    # Evaluate both candidates independently with the same outgoing
    # point conditions. Their prices cannot suppress one another.
    histories = []
    for slot in (1, 2):
        meters = []
        histories.append(meters)
        actor = _candidate(oracle, c, table, source, slot)
        for tick, mask in enumerate(c["keys"][:7]):
            actor.path.clear()
            actor.begin()
            actor.sample(mask)
            actor.animate()
            meters.append(_read(n, actor.point + 0x108, "f"))
            if actor.current == ids["AlphaCounter"]:
                selected.append([tick, slot])
                break
            if actor.current != source:
                raise UnsupportedTransition("unexpected offscreen selector")
    if len(selected) > 1:
        raise UnsupportedTransition("ambiguous counter selection")
    if not selected:
        if c["meter"] >= 100:
            result["unreached"] = "no native activation at sufficient meter"
        if histories[0] != histories[1]:
            raise UnsupportedTransition("ambiguous rejected selector meter")
        for tick, meter in enumerate(histories[0]):
            result["frames"].append(dict(tick=tick, slot=0, active=0, meter=meter,
                                         move=-1, pose=0, x=0, y=0, vx=0, vy=0, facing=0))
        return
    when, slot = selected[0]
    if when != 4 or slot != c["slot"] or c["meter"] < 100:
        result["unreached"] = "unintended native activation"
    actor = _candidate(oracle, c, table, source, slot)
    mirror = copy(n)
    mirror.entity += 0x40000
    enemy = _RosterPoint(mirror, oracle.table(c["opponent"]), not c["right"], actor.enemy_x, 780, 500)
    enemy.set(0x19, 3-player)
    n.put(enemy.actor + 0x2d8, "I", actor.point)
    n.put(actor.actor + 0x2d8, "I", enemy.actor)
    n.put(actor.point + 0x2d8, "I", enemy.actor)
    ordinal = c["ordinals"][slot-1]
    assist = ids["Assist_Called_DoAction"]
    target = table.moves[assist]["transitions"][ordinal]["target"]
    result.update(ordinal=ordinal, target=target)
    definition = _read(n, actor.actor + 0x330, "I")
    n.put(definition + 0x300, "I", table.prepare(assist))
    n.put(definition + 0x37c, "i", ordinal)
    actor.set(0x1f, actor.x)
    actor.set(0x20, n.floor)
    actor.set(0x97, 0)
    actor.viewport = enemy.viewport = _Viewport(actor)
    pair = (actor, enemy) if player == 1 else (enemy, actor)
    actor.viewport.pair(*pair, True)
    reserve.install_categories(oracle, (actor, enemy))
    if not hasattr(oracle, "reserve_decks"):
        oracle.reserve_decks = {}
        n.cpu.mem_map(children.BASE, children.entities.STRIDE * 2 * children.LIMIT)
    actor.spawn_objects = children._Objects(oracle.collision, pair, player-1, oracle.reserve_decks, {"seeded"})
    pending = active = 0
    for tick, mask in enumerate(c["keys"]):
        actor.path.clear()
        if tick == 23:
            if "view" not in c:
                raise UnsupportedTransition("missing hidden launch environment")
            actor.set(0xf, c["view"][0])
            actor.set(0x10, c["view"][1])
        enemy.advance(0)
        actor.advance(mask)
        if actor.current == ids["AlphaCounter"] and not pending:
            pending = slot
            result["debit"] = [tick, _read(n, actor.point + 0x108, "f")]
        if actor.slot(0x93):
            if active or not pending or actor.slot(0x93) != pending:
                raise UnsupportedTransition("unexpected Stunt Double slot request")
            active = _switch(actor, enemy, player)
            result["handoff"] = tick
            result["switch_path"] = actor.path.copy()
        row = dict(tick=tick, slot=pending, active=active, move=-1, pose=0, x=0, y=0, vx=0, vy=0, facing=0,
                   meter=actor.slot(0x42) if active else _read(n, actor.point + 0x108, "f"))
        if active:
            row.update(move=actor.current, pose=actor.pose, x=actor.x, y=actor.y,
                       vx=actor.slot(0x9e), vy=actor.slot(0x9f), facing=int(actor.right))
        result["frames"].append(row)
        if ids["DHC_EndBranch"] in actor.path:
            result["branch"] = actor.path.copy()
            if (not active or ids["AlphaCounter_ToAnim"] not in actor.path or
                    assist not in actor.path or target not in actor.path):
                result["unreached"] = "unexpected Stunt Double end branch"
            return
        if actor.spawn_objects.live or actor.eligible():
            raise UnsupportedTransition("interactive actor before assist startup")
    raise UnsupportedTransition("no assist dispatch within observation window")


if __name__ == "__main__":
    args = parser(__doc__, "roster-stunts").parse_args()
    files = [Path(__file__), *recovery.paths(recovery.SOURCES), Path(recovery.__file__)]
    raise SystemExit(verify(args, "Stunt Double entry", files, cases, measure, host, restore=True))
