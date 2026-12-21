"""Run Marie's grounded heavy Gigan assist against a live, neutral point."""

from functools import partial
from pathlib import Path
import json
import struct

from filia_reference import UnsupportedTransition
import roster_reserve as base
import roster_reserve_children as children
import roster_reserve_recovery as recovery
from roster_reserve_tools import command, parser, verify

CONTACT_FIELDS = ("move", "signal", "hits", "blocks", "p2_life", "p2_pose", "p2_stop",
                  "punch_move", "punch_pose", "punch_x", "punch_y", "punch_stop")


def cases(binary, data, name):
    if name == "marie":
        for c in children.cases(binary, data, name):
            if c["target"] == 177:
                yield c


def measure(oracle, c, result):
    if (c["character"] != "marie" or c["opponent"] != "marie" or c["probe"] != "named" or
            c["target"] != 177 or c["gap"] != 1300 or c["behind"]):
        raise ValueError("Expected the grounded heavy punch and stationary mirror")
    recovery._configure(oracle)
    reserve, start, lead, target = recovery._actors(oracle, c)
    # Use the original camera with both points. The named-only setup
    # disables movement clipping and leaves the victim's record unbound.
    reserve.native = oracle.native
    reserve.paired = True
    reserve.apply_frame = partial(children._emit, reserve)
    # Follow the fist and the voice after the owner enters her exit.
    reserve.tables.supported = set(reserve.tables.supported) | {
        m["index"] for m in reserve.tables.moves
        if m["name"].startswith(("Offscreen_Idle", "JumpToOffscreen"))}
    pair = (lead, target) if c["player"] == 1 else (target, lead)
    scene, manager = oracle.collision, reserve.spawn_objects
    exits = result["removed"] = []
    impulses = result["recoil"] = []
    moves = result["moves"] = []
    result["impacts"] = []
    fist = None
    for tick in range(480):
        reserve.path.clear()
        reserve.children.clear()
        reserve.viewport.pair(*pair, tick == 0)
        lead.enemy_x = reserve.enemy_x = target.x
        target.enemy_x = lead.x
        reserve.set(8, int(target.threat))
        target.set(8, int(lead.threat))
        frozen = target.slot(0x34) > 0
        for actor in (*pair, reserve):
            if actor.slot(0x34) > 0:
                scene.freeze(actor, 0)
            else:
                actor.advance(0)
        if tick == 0:
            result["dispatch"] = reserve.path.copy()
            latch, = struct.unpack("<i", oracle.native.cpu.mem_read(reserve.actor + 0x354, 4))
            if reserve.path[:3] != [start, start, c["target"]] or latch < 3:
                result["unreached"] = "original did not select configured action"
                return
        if "departure" not in result:
            if reserve.move["name"] in base.DEPARTURE:
                result.update(departure=reserve.move["name"], exit_tick=tick)
            elif not moves or reserve.current != moves[-1][1]:
                moves.append([tick, reserve.current])
        if not frozen and target.slot(0x5f) > 0:
            # The incoming descriptor identifies the reserve as the source,
            # even though child 35 made contact. Check that pointer before
            # push_force uses it for the original 0049bf24 impulse.
            source, = struct.unpack("<I", oracle.native.cpu.mem_read(target.actor + 0x37c, 4))
            if source != reserve.actor:
                raise UnsupportedTransition("unknown punch recoil owner")
            scene.push_force(target, reserve)
            dx, = struct.unpack("<f", oracle.native.cpu.mem_read(reserve.actor + 0x328, 4))
            impulses.append([tick, dx, reserve.x])
        scene.tick_stun(reserve)
        scene.tick_stun(target)
        scene.separate(lead, target)
        previous = manager.live.copy()
        manager.advance()
        for body in previous:
            if body not in manager.live:
                exits.append([tick, body.child, body.current])
        if reserve.eligible() or target.eligible() or lead.eligible():
            raise UnsupportedTransition("unexpected direct attack in child contact fixture")
        for body in manager.live:
            if body.child == 35 and body.current not in (17, 18):
                if fist is not None and fist is not body:
                    raise UnsupportedTransition("multiple active punches")
                fist = body
        hits = manager.hits
        manager.served = False
        manager.contacts()
        if manager.hits != hits:
            if fist not in manager.live or not fist.connected or not fist.hit:
                raise UnsupportedTransition("unsupported Gigan contact")
            owner, = struct.unpack("<I", oracle.native.cpu.mem_read(target.actor + 0x37c, 4))
            if owner != reserve.actor:
                raise UnsupportedTransition("unexpected punch owner on contact")
            result["impacts"].append(dict(tick=tick, move=fist.current, pose=fist.pose,
                                          damage=fist.hit["damage"], child_stop=int(fist.slot(0x34)),
                                          victim_stop=int(target.slot(0x34)), life=int(target.slot(0x40)),
                                          victim_move=target.current, victim_pose=target.pose))
        if "departure" not in result:
            row = reserve.snapshot()
            row.update(tick=tick, selected=result["dispatch"][2], children=len(reserve.children),
                       child_x=reserve.children[0][1] if reserve.children else 0,
                       signal=int(reserve.slot(0xad)), hits=manager.hits, blocks=manager.blocks,
                       p2_life=int(target.slot(0x40)), p2_pose=target.pose, p2_stop=int(target.slot(0x34)),
                       punch_move=fist.current if fist else 0, punch_pose=fist.pose if fist else 0,
                       punch_x=fist.x if fist else 0, punch_y=fist.y if fist else 0,
                       punch_stop=int(fist.slot(0x34)) if fist else 0)
            result["frames"].append({k: row[k] for k in (*base.FIELDS["named"], *CONTACT_FIELDS)})
        elif not manager.live:
            result.update(created=manager.created.copy(), actor_updates=manager.updates)
            if manager.hits != 1 or manager.blocks or not result["impacts"]:
                result["unreached"] = "heavy punch did not land as a single unblocked hit"
            return
    raise UnsupportedTransition("active reserve or child after observation window")


def host(binary, data, trials, restore=False):
    requests = []
    for c in trials:
        line = [c["id"], c["character"], c["opponent"], c["player"] - 1, int(c["right"]),
                json.dumps(c["name"]), c["gap"], c["behind"]]
        requests.append(" ".join(map(str, line)))
    mode = "--roster-assist-punch" + ("-restore" if restore else "")
    out = {c["id"]: [] for c in trials}
    fields = (*base.FIELDS["named"], *CONTACT_FIELDS)
    for row in command(binary, data, mode, requests):
        key, *tokens = row.split()
        if tokens[0] == "failed" and not out[key]:
            out[key] = " ".join(tokens[1:])
        elif isinstance(out[key], list) and int(tokens[0]) == len(out[key]):
            out[key].append(dict(zip(fields, map(float, tokens), strict=True)))
        else:
            raise ValueError(f"Unexpected punch row {row}")
    if not all(out.values()):
        raise ValueError("Missing punch comparison")
    return out


if __name__ == "__main__":
    args = parser(__doc__, "roster-reserve-punch").parse_args()
    args.character = args.character or ["marie"]
    sources = [Path(__file__), Path(children.__file__), Path(recovery.__file__),
               *recovery.paths(recovery.SOURCES + recovery.EXTRA)]
    raise SystemExit(verify(args, "reserve punch contact", sources, cases, measure, host, restore=True))
