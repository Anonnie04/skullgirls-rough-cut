"""Check named Filia reserves from the grounded action dispatcher through attack recovery."""

import argparse
from copy import copy
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import struct
import subprocess
import sys

from filia_inventory import B, D, F, LK, LP, ROOT, _first_contact, named_assists
from filia_reference import FiliaReference, SUPPORTED, _Collision, _Throw, _Trial, _Viewport
from filia_team import TeamActor


FIELDS = ("tick", "selected", "pose", "x", "y", "vx", "vy", "facing", "active", "damage", "eligible",
          "spikes", "spike_x")
CONTACT_FIELDS = ("tick", "pose", "x", "y", "facing", "holding", "hits", "p2_life",
                  "p2_x", "p2_y", "p2_pose", "p2_facing", "p2_vx", "p2_vy")
STRIKE_FIELDS = ("tick", "pose", "x", "y", "facing", "hits", "blocked", "stop", "p2_life",
                 "p2_x", "p2_y", "p2_pose", "p2_facing", "p2_stop", "p2_vx", "p2_vy")
FLOAT_FIELDS = {"x", "y", "vx", "vy", "spike_x", "p2_x", "p2_y", "p2_vx", "p2_vy"}
END_MOVES = {20, 21, 23, 440, 451, 463}


@dataclass(frozen=True)
class Case:
    name: str
    ordinal: int
    target: int
    right: bool
    tech_tick: int | None = None
    mask: int | None = None

    @property
    def id(self):
        if self.mask is not None:
            label = "block" if self.mask else "hit"
        else:
            label = {None: "named", -1: "grab", 20: "tech-last", 21: "tech-late"}[self.tech_tick]
        return f"{self.name}.{label}.{'r' if self.right else 'l'}"


def cases(table, contacts=False, strikes=False):
    for entry in named_assists(table):
        target = entry["target"]
        if contacts and target not in (117, 118):
            continue
        if strikes and not 97 <= target <= 110:
            continue
        for right in (True, False):
            if strikes:
                _, _, height = _first_contact(table["moves"][target])
                back = F if right else B
                for mask in (0, back | (D if height == 2 else 0)):
                    yield Case(entry["name"], entry["ordinal"], target, right, mask=mask)
            else:
                for tech in ((-1, 20, 21) if contacts else (None,)):
                    yield Case(entry["name"], entry["ordinal"], target, right, tech)


def grounded_reserve(ref, case, contact=False):
    # Give a long Hairball or heavy Ringlet enough room to miss the dummy.
    gap = 1300 if case.target in (141, 143, 145, 148, 149, 150) else 780
    if contact:
        gap = 95
    actor = TeamActor(ref, case.right, 1, False, 1500 if case.right else 2250, gap)
    actor.paired = contact
    actor.current = 458
    actor.move = actor.tables.moves[actor.current]
    actor.set(0x27, actor.current)
    source = actor.tables.prepare(actor.current)
    native = actor.native
    native.put(actor.actor + 0x2EC, "I", source)
    definition, = struct.unpack("<I", native.cpu.mem_read(actor.actor + 0x330, 4))
    # 00499fa1 recognizes the dispatcher from the definition. Its second
    # immediate record sets PlayAssistMotion (slot 0x97). The native selector
    # then takes the configured ordinal, including taunt 169, with no buttons.
    native.put(definition + 0x300, "I", source)
    native.put(definition + 0x37C, "i", case.ordinal)
    actor.set(0x97, 0)
    if actor.slot(0x1B) != 0 or actor.y != 0 or not actor.support:
        raise ValueError(f"Invalid reserve setup for {case.id}")
    return actor


def checked_dispatch(actor, case):
    dispatch = actor.path.copy()
    latch, = struct.unpack("<i", actor.native.cpu.mem_read(actor.actor + 0x354, 4))
    if dispatch[:3] != [458, 458, case.target] or latch < 3:
        raise ValueError(f"Original failed to select {case.id}: {dispatch}")
    return dispatch


def native_frames(ref, case):
    actor = grounded_reserve(ref, case)
    frames, moves = [], []
    for tick in range(300):
        actor.path.clear()
        row = actor.advance(0)
        if not tick:
            dispatch = checked_dispatch(actor, case)
        if actor.current in END_MOVES:
            if not frames:
                raise ValueError(f"No visible attack for {case.id}")
            return frames, dispatch, moves
        if not moves or moves[-1][1] != actor.current:
            moves.append([tick, actor.current])
        frames.append(dict(row, tick=tick, selected=dispatch[2]))
    raise ValueError(f"Unterminated assist {case.id}")


def contact_actors(ref, case):
    reserve = grounded_reserve(ref, case, contact=True)
    native = copy(ref.native)
    native.entity += 0x40000
    target = _Trial(native, ref.tables, ref.fighter, not case.right, reserve.enemy_x, 95, paired=True)
    lead = None
    if case.mask is not None:
        # Match the strike host. The opposing point is 95 units ahead of
        # the reserve, while the reserve's own point stands 215 behind it.
        owner = copy(ref.native)
        owner.entity += 0x20000
        lead = _Trial(owner, ref.tables, ref.fighter, case.right, reserve.x - 215 * reserve.sign, 310, paired=True)
        reserve.point = lead.actor
    view = _Viewport(lead or reserve)
    reserve.viewport = target.viewport = view
    if lead is not None:
        lead.viewport = view
    # The reserve's opponent is the defender. The defender's opponent
    # pointer must still refer to the reserve's own active teammate.
    native.put(reserve.actor + 0x2D8, "I", target.actor)
    native.put(target.actor + 0x2D8, "I", reserve.point)
    native.put(reserve.point + 0x2D8, "I", target.actor)
    for slot, value in ((0x19, 2), (0x1A, 1), (0x26, 0), (0x40, 15500), (0x41, 15500)):
        target.set(slot, value)
    return reserve, target, lead, view


def contact_frames(ref, case, scene):
    reserve, target, _, view = contact_actors(ref, case)
    hits = [0, 0]
    frames, moves = [], []
    for tick in range(120):
        view.pair(reserve, target, tick == 0)
        reserve.enemy_x, target.enemy_x = target.x, reserve.x
        reserve.set(8, int(target.threat))
        target.set(8, int(reserve.threat))
        tech = LP | LK if tick == case.tech_tick else 0
        if reserve.slot(0x34) or target.slot(0x34):
            raise ValueError(f"Unexpected freeze during {case.id}")
        holding = reserve.holding
        reserve.path.clear()
        reserve.advance(0)
        if not tick:
            dispatch = checked_dispatch(reserve, case)
        if reserve.current == 440:
            break
        if holding:
            holding.tick(tech)
        else:
            target.advance(tech)
        scene.tick_stun(reserve)
        scene.tick_stun(target)
        # Reserves do not take part in point-to-point body separation.
        # The native contact routine installs both capture pointers. The
        # ongoing throw follows the same victim record clock as a point.
        if not holding and reserve.eligible():
            if scene.native_contact(reserve, target) != "capture":
                raise ValueError(f"Reserve missed the intended capture for {case.id}")
            _Throw(scene, reserve, target, hits)
        if not moves or moves[-1][1] != reserve.current:
            moves.append([tick, reserve.current])
        frames.append(dict(tick=tick, pose=reserve.pose, x=reserve.x, y=reserve.y, facing=int(reserve.right),
                           holding=int(bool(reserve.holding)), hits=hits[0], p2_life=int(target.slot(0x40)),
                           p2_x=target.x, p2_y=target.y, p2_pose=target.pose, p2_facing=int(target.right),
                           p2_vx=target.sign * target.slot(0x9E), p2_vy=target.slot(0x9F)))
    else:
        raise ValueError(f"Reserve failed to enter departure for {case.id}")
    teched = any(move == 125 for _, move in moves)
    if (not any(row["holding"] for row in frames) or frames[-1]["holding"] or
            teched != (case.tech_tick == 20) or hits[0] != (1 if teched else 5)):
        raise ValueError(f"Unexpected original throw outcome for {case.id}")
    return frames, dispatch, moves


def strike_frames(ref, case, scene):
    reserve, target, lead, view = contact_actors(ref, case)
    lead.body, target.body = scene.body(lead), scene.body(target)
    frames, moves = [], []
    for tick in range(120):
        view.pair(lead, target, tick == 0)
        lead.enemy_x = reserve.enemy_x = target.x
        target.enemy_x = lead.x
        # 004981d0 reads the opposing point through +0x2D8 for facing and
        # slot 8. The defender must not turn when the reserve's s.MK crosses.
        reserve.set(8, int(target.threat))
        target.set(8, int(lead.threat))
        lead.advance(0)
        reserve.path.clear()
        reserve.advance(0)
        if not tick:
            dispatch = checked_dispatch(reserve, case)
        if reserve.current in END_MOVES:
            break
        # Back or down-back is held from tick zero. The point remains
        # neutral, so the defender can walk back before the hit arrives.
        target.advance(case.mask)
        scene.tick_stun(reserve)
        scene.tick_stun(target)
        scene.separate(lead, target)
        contact = scene.native_contact(reserve, target) if reserve.eligible() else None
        if not moves or moves[-1][1] != reserve.current:
            moves.append([tick, reserve.current])
        frames.append(dict(tick=tick, pose=reserve.pose, x=reserve.x, y=reserve.y, facing=int(reserve.right),
                           hits=int(contact is False), blocked=int(contact is True), stop=int(reserve.slot(0x34)),
                           p2_life=int(target.slot(0x40)), p2_x=target.x, p2_y=target.y, p2_pose=target.pose,
                           p2_facing=int(target.right), p2_stop=int(target.slot(0x34)),
                           p2_vx=target.sign * target.slot(0x9E), p2_vy=target.slot(0x9F)))
        if contact is not None:
            if contact is not bool(case.mask):
                raise ValueError(f"Original did not produce the requested hit or guard for {case.id}")
            return frames, dispatch, moves
    raise ValueError(f"Original did not reach first contact for {case.id}")


def host_frames(binary, data, trials, contacts=False, strikes=False):
    fields = STRIKE_FIELDS if strikes else CONTACT_FIELDS if contacts else FIELDS
    mode = "--assist-strikes" if strikes else "--assist-throws" if contacts else "--named-assists"
    lines = []
    for case in trials:
        args = [case.id, int(case.right), case.name]
        if strikes:
            args.append(case.mask)
        elif contacts:
            args.append(case.tech_tick)
        lines.append(" ".join(map(str, args)) + "\n")
    result = subprocess.check_output([binary, data, mode], input="".join(lines), text=True, timeout=120)
    rows = {case.id: [] for case in trials}
    for line in result.splitlines():
        name, *values = line.split()
        if name not in rows or len(values) != len(fields):
            raise ValueError(f"Unexpected named assist output: {line}")
        frame = {key: float(v) if key in FLOAT_FIELDS else int(v) for key, v in zip(fields, values)}
        if frame["tick"] != len(rows[name]) or not all(math.isfinite(v) for v in frame.values()):
            raise ValueError(f"Invalid named assist frame: {line}")
        rows[name].append(frame)
    return rows


def equal(key, original, actual):
    return original == actual or (key in FLOAT_FIELDS and
                                  struct.pack("<f", original) == struct.pack("<f", actual))


def compare(ref, binary, data, trials, contacts=False, strikes=False):
    output = host_frames(binary, data, trials, contacts, strikes)
    fields = STRIKE_FIELDS if strikes else CONTACT_FIELDS if contacts else FIELDS
    scene = _Collision(ref) if contacts or strikes else None
    results = []
    for case in trials:
        if strikes:
            expected, dispatch, moves = strike_frames(ref, case, scene)
        elif contacts:
            expected, dispatch, moves = contact_frames(ref, case, scene)
        else:
            expected, dispatch, moves = native_frames(ref, case)
        actual = output[case.id]
        first = None
        for tick, (a, b) in enumerate(zip(expected, actual)):
            diff = {k: [a[k], b[k]] for k in fields if not equal(k, a[k], b[k])}
            if diff:
                first = dict(tick=tick, differences=diff)
                break
        if not first and len(expected) != len(actual):
            first = dict(tick=min(len(actual), len(expected)), lengths=[len(expected), len(actual)])
        result = dict(id=case.id, name=case.name, ordinal=case.ordinal, expected_move=case.target,
                      dispatch=dispatch, moves=moves, status="different" if first else "matched",
                      ticks=len(expected), host_ticks=len(actual), first=first)
        if strikes:
            last = expected[-1]
            result.update(mask=case.mask, contact=last["tick"], hits=last["hits"],
                          blocked=last["blocked"], p2_life=last["p2_life"])
        elif contacts:
            held = [r["tick"] for r in expected if r["holding"]]
            result.update(tech_tick=case.tech_tick, grab=held[0], release=held[-1] + 1,
                          hits=expected[-1]["hits"], p2_life=expected[-1]["p2_life"])
        else:
            result.update(active_ticks=sum(f["active"] for f in expected),
                          eligible_ticks=sum(f["eligible"] for f in expected),
                          spike_ticks=sum(f["spikes"] for f in expected))
        results.append(result)
    failures = sum(row["first"] is not None for row in results)
    return dict(cases=len(results), matched=len(results) - failures, different=failures,
                ticks=sum(row["ticks"] for row in results), fields=fields, results=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--build", type=Path, default=ROOT / "build/filia-parity")
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--runner", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--contacts", action="store_true", help="Check reserve throws against a Filia defender")
    mode.add_argument("--strikes", action="store_true", help="Check reserve normals through first hit or block")
    parser.add_argument("--filter", help="Regular expression applied to the case ID")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    suffix = ".exe" if sys.platform == "win32" else ""
    ref = FiliaReference(args.exe, args.build / ("skullgirls-foit-dump" + suffix), args.data, args.modules)
    ref.native.set_floor(64)
    trials = [c for c in cases(ref.fighter, args.contacts, args.strikes)
              if not args.filter or re.search(args.filter, c.id)]
    if not trials:
        parser.error("No matching named assists")
    extra = {169, 440, 451, 458, 463, 467} - SUPPORTED
    try:
        SUPPORTED.update(extra)
        report = compare(ref, args.runner or args.build / ("filia-trace" + suffix), args.data, trials,
                         args.contacts, args.strikes)
    finally:
        SUPPORTED.difference_update(extra)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"{report['matched']}/{report['cases']} named assists matched, {report['ticks']} original ticks")
    for row in report["results"]:
        if row["first"]:
            print(row["id"], row["first"])
    return int(bool(report["different"]))


if __name__ == "__main__":
    sys.exit(main())
