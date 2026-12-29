"""Compare grounded reserve selection, action, first strikes and throw outcomes."""

from collections import defaultdict
from copy import copy
from functools import partial
import json
from pathlib import Path
import re
import struct

from filia_inventory import D, B, F, LK, LP, _first_contact
from filia_named_assists import CONTACT_FIELDS, STRIKE_FIELDS
from filia_reference import UnsupportedTransition, _Trial, _Viewport
from original_floor import AirRecords
from original_toss import spawn_at
import roster_anchors
import roster_categories as categories
import roster_contacts
import roster_predicates
import roster_spawn_scene as children
from roster_inventory import load_table
from roster_named_assists import headers
from roster_reference import _RosterPoint
from roster_team import Reserve
from roster_reserve_tools import command, parser, runner, verify

FIELDS = {
    "named": ("tick", "selected", "pose", "x", "y", "vx", "vy", "facing", "active",
              "damage", "eligible", "children", "child_x"),
    "strike": STRIKE_FIELDS, "throw": CONTACT_FIELDS,
}
MODES = {"named": "named-assists", "strike": "assist-strikes", "throw": "assist-throws"}
DEPARTURE = {"Stand", "Crouch", "Uncrouching", "JumpToOffscreen",
             "NotPoint_ExitScreen", "NotPoint_ExitScreen_Taunt", "Offscreen_Idle"}


def cases(binary, data, name):
    labels = headers(binary, data, [name])[name]
    moves = load_table(name, binary.with_name("skullgirls-foit-dump" + runner.EXT), data)["moves"]
    entries = next(m["transitions"] for m in moves if m["name"] == "Assist_Called_DoAction")
    if len(entries) != len(labels):
        raise ValueError("Assist header and dispatcher disagree")
    for label in dict.fromkeys(labels):
        ordinal = labels.index(label)
        target = entries[ordinal]["target"]
        move = moves[target]
        for side in (1, 2):
            for right in (True, False):
                def trial(probe, variant, opponent, gap, behind, defense=-1):
                    ident = f"{name}.vs-{opponent}.p{side}.{variant}-{ordinal}.{'r' if right else 'l'}"
                    return dict(id=ident, character=name, opponent=opponent, player=side,
                                right=right, name=label, ordinal=ordinal, target=target,
                                probe=probe, intent=variant, gap=gap, behind=behind, defense=defense)
                yield trial("named", "action", name, 1300, 0)
                for opponent in (name, "filia"):
                    if move["name"].startswith("s.Throw"):
                        behind = 725 if "Back" in move["name"] else 215
                        for intent, tick in (("grab", -1), ("tech-last", 20), ("tech-late", 21)):
                            yield trial("throw", intent, opponent, 95, behind, tick)
                    elif re.fullmatch(r"[sc]\.[WLMH][PK]", move["name"]):
                        try:
                            height = _first_contact(move)[2]
                        except ValueError:
                            height = None
                        back = F if right else B
                        gap = 70 if name == "parasoul" and move["name"] == "c.HK" else 95
                        yield trial("strike", "hit", opponent, gap, 215, 0)
                        yield trial("strike", "block", opponent, gap, 215, back | (D if height == 2 else 0))


class _Reserve(Reserve):
    """Probe emission requests before the child clocks in an isolated assist."""

    def apply_frame(self, frame, *, variant=False):
        for spawn in frame["spawns"]:
            index = spawn["child"]
            if index == 0xffff:
                if spawn["script"]:
                    raise UnsupportedTransition("shared effect script on reserve")
                continue
            if self.probe != "named":
                if index not in self.tables.visual or spawn["script"]:
                    self.spawn_objects.spawn(self, spawn)
                continue
            if getattr(self, 'full_child_clocks', False):
                child = self.spawn_objects.spawn(self, spawn)
                self.children.append((index, child.x))
                continue
            scratch = copy(self.native)
            scratch.entity += 0x60000
            x, y = spawn_at(scratch, self.right, spawn, self.x, self.y, self.slot(0xA4), self.slot(0xA5))
            if spawn["script"]:
                for op, _, a, b, dest in spawn["script"]:
                    if op >= 118 or dest[0] not in (1, 9, 32, 40) or any(v[0] not in (0, 1, 4, 9, 17, 32, 36, 40, 145)
                                                                      for v in (a, b)):
                        raise UnsupportedTransition(f"reserve child {index} initializer {op}")
                child = AirRecords(scratch, self.fighter["children"][index], self.right, 0, x, y, 0, 0)
                scratch.put(child.actor + 0x2D4, "I", self.actor)
                scratch.put(child.actor + 0x2D8, "I", self.actor + 0x2000)
                scratch.put(child.actor + 0x2E4, "I", self.actor)
                child.dispatch(spawn["script"])
            self.children.append((index, x))
        _Trial.apply_frame(self, dict(frame, spawns=[]), variant=variant)


def install_categories(oracle, actors):
    n = oracle.native
    if not hasattr(oracle, "reserve_registry"):
        oracle.reserve_registry = {}
        oracle.reserve_original = bytes(n.cpu.mem_read(0xC60314, 8))
        n.cpu.mem_map(categories.BASE, categories.SIZE)
    n.cpu.mem_write(0xC60314, oracle.reserve_original)
    for actor in actors:
        if actor.tables.arguments[2] in ("cerebella", "umbrella"):
            actor.matches = partial(roster_predicates._match, actor, actor.matches)
    affected = [a for a in actors if a.tables.arguments[2] in ("annie", "marie")]
    if not affected:
        return
    key = tuple((a.actor, a.tables.index) for a in affected)
    if key not in oracle.reserve_registry:
        oracle.reserve_registry[key] = categories._registry({a.actor: a.tables.definitions for a in affected})
    data, root, size = oracle.reserve_registry[key]
    n.cpu.mem_write(categories.BASE, data)
    n.put(0xC60314, "II", root, size)
    for actor in affected:
        actor.dispatch = partial(categories._dispatch, actor)


def grounded(oracle, c):
    table, n = oracle.table(c["character"]), oracle.native
    right, gap = c["right"], c["gap"]
    n.put(0xC5EFE4, "I", 1)
    table.supported = set(table.supported) | {m["index"] for m in table.moves
                                             if m["name"] in DEPARTURE | {"Assist_Called_DoAction"}}
    source = next(m["index"] for m in table.moves if m["name"] == "Assist_Called_DoAction")
    if table.moves[source]["transitions"][c["ordinal"]]["target"] != c["target"]:
        raise ValueError("Changed name mapping")
    reserve = _Reserve(n, table, right, 1500 if right else 2250, gap, 500)
    reserve.probe, reserve.children = c["probe"], []
    reserve.full_child_clocks = c.get('full_child_clocks', False)
    reserve.configure(1, False, source, c["player"])
    n.put(reserve.actor + 0x2000 + 0x64, "f", 3 - c["player"])
    n.put(reserve.actor + 0x2000 + 0x280, "ff", reserve.enemy_x, n.floor)
    n.put(reserve.actor + 0x2000 + 0x2F4, "ff", reserve.enemy_x, n.floor)
    definition, = struct.unpack("<I", n.cpu.mem_read(reserve.actor + 0x330, 4))
    n.put(definition + 0x300, "I", table.prepare(source))
    n.put(definition + 0x37C, "i", c["ordinal"])
    reserve.set(0x97, 0)
    return reserve, source


def actors(oracle, c, reserve):
    if c["opponent"] not in (c["character"], "filia"):
        raise ValueError("Ineligible reserve opponent")
    n, near, far = oracle.native, copy(oracle.native), copy(oracle.native)
    near.entity += 0x20000
    far.entity += 0x40000
    gap = c["gap"] + c["behind"]
    lead = _RosterPoint(near, reserve.tables, reserve.right, reserve.x - reserve.sign*c["behind"], gap, 500)
    target = _RosterPoint(far, oracle.table(c["opponent"]), not reserve.right, reserve.enemy_x, gap, 500)
    # The practice team uses full 15,500 HP actors. FOIT defaults
    # precede the team-size and active point initialization.
    for actor, player in ((lead, c["player"]), (target, 3-c["player"])):
        for slot, value in ((0x19, player), (0x1A, 1), (0x26, 0), (0x40, 15500), (0x41, 15500)):
            actor.set(slot, value)
    reserve.point = lead.actor
    for source, other in ((reserve, target), (lead, target), (target, lead)):
        n.put(source.actor + 0x2D8, "I", other.actor)
    reserve.viewport = lead.viewport = target.viewport = _Viewport(lead)
    lead.body, target.body = oracle.collision.body(lead), oracle.collision.body(target)
    if not hasattr(oracle, "reserve_decks"):
        n.cpu.mem_map(children.BASE, children.entities.STRIDE * 2 * children.LIMIT)
        oracle.reserve_decks = {}
        roster_contacts.configure(oracle)
    pair = (reserve, target) if c["player"] == 1 else (target, reserve)
    reserve.spawn_objects = children._Objects(oracle.collision, pair, c["player"] - 1,
                                             oracle.reserve_decks, {"seeded"})
    return lead, target


def _run(oracle, c, result):
    roster_anchors.configure(oracle)
    reserve, source = grounded(oracle, c)
    frames, moves = result["frames"], []
    result["moves"] = moves
    action, strike = c["probe"] == "named", c["probe"] == "strike"
    side, scene = c["player"] - 1, oracle.collision
    hits = [0, 0]
    if action:
        # No point pair or wall clipping runs in the isolated grounded
        # fixture. In particular a stale camera must not relocate the actor.
        reserve.paired = False
        if reserve.full_child_clocks:
            # Retain actual point/opponent relations for child initializer
            # and parent writes. The isolated action still has no collision
            # or camera pass, just as the matching host probe declares.
            lead, target = actors(oracle, c, reserve)
        install_categories(oracle, (reserve,))
    else:
        lead, target = actors(oracle, c, reserve)
        install_categories(oracle, (reserve, lead, target))
    for tick in range(240 if action else 120):
        reserve.path.clear()
        reserve.children.clear()
        if not action:
            attached = reserve.holding
            pair = (lead, target) if strike else (reserve, target)
            reserve.viewport.pair(*(pair[::-1] if side else pair), tick == 0)
            lead.enemy_x = reserve.enemy_x = target.x
            target.enemy_x = lead.x
            reserve.set(8, int(target.threat))
            target.set(8, int(lead.threat))
            lead.advance((B if reserve.right else F) if 60 <= tick < 78 else 0)
        if reserve.slot(0x34) > 0:
            scene.freeze(reserve, 0)
            row = reserve.snapshot()
        else:
            row = reserve.advance(0)
        if tick == 0:
            result["dispatch"] = reserve.path.copy()
            latch, = struct.unpack("<i", oracle.native.cpu.mem_read(reserve.actor + 0x354, 4))
            if reserve.path[:3] != [source, source, c["target"]] or latch < 3:
                result["unreached"] = "original did not select configured action"
                return
        if reserve.move["name"] in DEPARTURE:
            result["departure"] = reserve.move["name"]
            break
        if not moves or reserve.current != moves[-1][1]:
            moves.append([tick, reserve.current])
        if action:
            row.update(tick=tick, selected=result["dispatch"][2],
                       children=len(reserve.children), child_x=reserve.children[0][1] if reserve.children else 0)
            frames.append({k: row[k] for k in FIELDS["named"]})
            if reserve.full_child_clocks:
                reserve.spawn_objects.advance()
            continue
        mask = c["defense"] if strike else LP | LK if tick == c["defense"] else 0
        if attached:
            attached.tick(mask)
        elif target.slot(0x34) > 0:
            scene.freeze(target, mask)
        else:
            target.advance(mask)
        scene.tick_stun(reserve)
        scene.tick_stun(target)
        if not attached and not reserve.holding:
            scene.separate(lead, target)
        reserve.spawn_objects.advance()
        for child in reserve.spawn_objects.live:
            if not child.paused and child.hit and child.pose > 1 and child.eligible():
                raise UnsupportedTransition(f"interactive reserve child {child.child}")
        contact = None
        if not attached and reserve.eligible():
            contact = scene.native_contact(reserve, target)
            if contact == "capture":
                if strike:
                    raise UnsupportedTransition("capture during reserve normal")
                scene.capture(reserve, target, hits, side)
            elif contact is not None and not strike:
                raise UnsupportedTransition("non-capture during reserve throw")
        sample = dict(tick=tick, pose=reserve.pose, x=reserve.x, y=reserve.y, facing=int(reserve.right),
                      holding=int(bool(reserve.holding)), hits=int(contact is False) if strike else hits[side],
                      blocked=int(contact is True), stop=int(reserve.slot(0x34)), p2_life=int(target.slot(0x40)),
                      p2_x=target.x, p2_y=target.y, p2_pose=target.pose, p2_facing=int(target.right),
                      p2_stop=int(target.slot(0x34)), p2_vx=target.sign*target.slot(0x9E), p2_vy=target.slot(0x9F))
        frames.append({k: sample[k] for k in FIELDS[c["probe"]]})
        if strike and contact is not None:
            if contact is not bool(c["defense"]):
                result["unreached"] = "wrong strike outcome"
            return
    else:
        raise UnsupportedTransition("action did not finish in observation window")
    if not frames:
        result["unreached"] = "action had no visible record"
    elif strike:
        result["unreached"] = "no strike contact"
    elif not action:
        tech = c["intent"] == "tech-last"
        teched = any("ThrowTeched" in reserve.tables.moves[i]["name"] for _, i in moves)
        if (not any(x["holding"] for x in frames) or frames[-1]["holding"] or teched != tech or
                (frames[-1]["p2_life"] < frames[0]["p2_life"]) == tech):
            result["unreached"] = "missing throw, release, damage or intended tech"


def measure(oracle, c, result):
    try:
        _run(oracle, c, result)
    except ValueError as exc:
        if str(exc) not in ("Unknown command predicate", "Unexpected command layout",
                            "Command condition too large"):
            raise
        raise UnsupportedTransition(str(exc)) from exc


def host(binary, data, trials, restore=False):
    groups = defaultdict(list)
    for c in trials:
        groups[c["probe"]].append(c)
    out = {}
    for kind, batch in groups.items():
        requests = []
        for c in batch:
            line = [c["id"], c["character"], c["opponent"], c["player"] - 1, int(c["right"]),
                    json.dumps(c["name"]), c["gap"], c["behind"]]
            if kind != "named":
                line.append(c["defense"])
            requests.append(" ".join(map(str, line)))
        mode = "--roster-" + MODES[kind] + ("-restore" if restore else "")
        pending = {c["id"]: [] for c in batch}
        for row in command(binary, data, mode, requests):
            ident, *tokens = row.split()
            frames = pending[ident]
            if tokens[0] == "failed":
                pending[ident] = " ".join(tokens[1:])
                continue
            if int(tokens[0]) != len(frames):
                raise ValueError(f"Non-sequential tick {row}")
            frames.append(dict(zip(FIELDS[kind], map(float, tokens), strict=True)))
        for ident, frames in pending.items():
            if not frames:
                raise ValueError(f"Missing host trace {ident}")
        out.update(pending)
    return out


if __name__ == "__main__":
    args = parser(__doc__, "roster-reserve").parse_args()
    files = [Path(__file__), *(Path(__file__).with_name(f + ".py") for f in
              ("filia_named_assists", "roster_named_assists", "roster_anchors", "roster_categories",
               "roster_inventory", "roster_contacts", "roster_predicates", "roster_spawn_scene",
               "roster_animation_flags", "roster_entities"))]
    raise SystemExit(verify(args, "grounded assists", files, cases, measure, host, restore=True))
