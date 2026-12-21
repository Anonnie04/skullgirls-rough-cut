"""Grounded throws with the two live camera points and fixed physical lead inputs."""

from pathlib import Path
import struct

from filia_inventory import B, F, LP, LK
from filia_reference import UnsupportedTransition
from roster_inventory import CHARACTERS
import roster_reserve_order as ordered
import roster_reserve as base
import roster_reserve_recovery as recovery
from roster_reserve_tools import parser, verify


def cases(binary, data, name):
    for c in base.cases(binary, data, name):
        if c["probe"] == "throw":
            yield c


def measure(oracle, c, result):
    if c["character"] not in CHARACTERS or c["probe"] != "throw":
        raise ValueError("Expected a supported throw")
    recovery._configure(oracle)
    reserve, source, lead, victim = recovery._actors(oracle, c)
    frames, moves, hits = result["frames"], [], [0, 0]
    result["moves"] = moves
    scene, side = oracle.collision, c["player"] - 1
    released = None
    for tick in range(360):
        reserve.path.clear()
        reserve.children.clear()
        attached = reserve.holding
        # The controlled camera always tracks the two point positions.
        # An attached reserve is not substituted for the team point.
        pair = (lead, victim)
        reserve.viewport.pair(*(pair[::-1] if side else pair), tick == 0)
        lead.enemy_x = reserve.enemy_x = victim.x
        victim.enemy_x = lead.x
        reserve.set(8, int(victim.threat))
        victim.set(8, int(lead.threat))
        mask = LP | LK if tick == c["defense"] else 0
        # During a capture, 0058C0A1 saves the pointer. The victim
        # follows the reserve at 0058C1A8, including the unlink tick.
        # On the next traversal it is back at its own earlier index.
        # Keep the original probe setup through the end of the link.
        if released is not None and side:
            ordered._point(scene, victim, mask)
        # Absolute team input persists through a back throw, even after
        # the reserve has turned away. The friendly point remains free.
        lead.advance((B if c["right"] else F) if 60 <= tick < 78 else 0)
        if released is not None and not side:
            ordered._point(scene, victim, mask)
        before = victim.slot(0x34)
        ordered._point(scene, reserve, 0)
        if tick == 0:
            result["dispatch"] = reserve.path.copy()
            latch, = struct.unpack("<i", oracle.native.cpu.mem_read(reserve.actor + 0x354, 4))
            if reserve.path[:3] != [source, source, c["target"]] or latch < 3:
                result["unreached"] = "original did not select configured action"
                return
        if reserve.move["name"] in base.DEPARTURE:
            result["departure"] = reserve.move["name"]
            break
        if not moves or reserve.current != moves[-1][1]:
            moves.append([tick, reserve.current])
        if attached:
            attached.tick(mask)
            if not reserve.holding and before != victim.slot(0x34):
                result["release"] = dict(tick=tick, move=reserve.current, before=before,
                                         after=victim.slot(0x34))
            if not reserve.holding and reserve.current == ordered.OWNERS.get(c["character"]):
                if victim.slot(0x34) or reserve.slot(0x34):
                    raise UnsupportedTransition("unexpected paused unlink")
                released = tick
                result["unlinked"] = tick
        elif released is None:
            ordered._point(scene, victim, mask)
        elif tick == released + 1:
            last, = struct.unpack("<I", scene.cpu.mem_read(reserve.actor + 0x2e0, 4))
            if last != victim.actor:
                raise UnsupportedTransition("unexpected post-throw recipient")
            result["write"] = dict(tick=tick, move=reserve.current, before=before,
                                   after=victim.slot(0x34), owner=reserve.slot(0x34))
        scene.tick_stun(reserve)
        scene.tick_stun(victim)
        manager = reserve.spawn_objects
        if not attached and not reserve.holding and not getattr(manager, "linked", None):
            scene.separate(lead, victim)
        manager.advance()
        if hasattr(victim, "spawn_objects"):
            victim.spawn_objects.advance()
            if any(actor.hit for actor in victim.spawn_objects.live):
                raise UnsupportedTransition("attacking tech child")
        ready = [actor for actor in manager.live if actor.hit and actor.pose > 1
                 and actor.eligible() and not actor.paused]
        if ready:
            if (c["character"] != "umbrella" or reserve.eligible()
                    or any(actor.child != 64 for actor in ready)):
                raise UnsupportedTransition("interactive reserve throw child")
            manager.contacts()
        if not attached and reserve.eligible():
            contact = scene.native_contact(reserve, victim)
            if contact == "capture" and released is None:
                scene.capture(reserve, victim, hits, side)
            elif contact is not None:
                raise UnsupportedTransition("unexpected reserve contact")
        frames.append(dict(tick=tick, pose=reserve.pose, x=reserve.x, y=reserve.y,
                           facing=int(reserve.right), holding=int(bool(reserve.holding)), hits=hits[side],
                           p2_life=int(victim.slot(0x40)), p2_x=victim.x, p2_y=victim.y,
                           p2_pose=victim.pose, p2_facing=int(victim.right),
                           p2_vx=victim.sign*victim.slot(0x9E), p2_vy=victim.slot(0x9F)))
    else:
        raise UnsupportedTransition("action did not finish in observation window")
    tech = c["intent"] == "tech-last"
    teched = any("ThrowTeched" in reserve.tables.moves[i]["name"] for _, i in moves)
    if (not any(x["holding"] for x in frames) or frames[-1]["holding"] or teched != tech
            or (frames[-1]["p2_life"] < frames[0]["p2_life"]) == tech or
            (c["character"] in ordered.OWNERS and not tech and "write" not in result)):
        result["unreached"] = "missing throw, release, damage, pause or intended tech"


if __name__ == "__main__":
    args = parser(__doc__, "roster-reserve-camera").parse_args()
    files = [Path(__file__), Path(ordered.__file__), Path(recovery.__file__),
             *recovery.paths(recovery.SOURCES + recovery.EXTRA)]
    raise SystemExit(verify(args, "reserve camera and release order", files, cases, measure,
                           base.host, restore=True))
