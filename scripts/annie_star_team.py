"""Legally enter Annie Star Power and preserve its manager across regular tags.

The native owner/child clocks and actual original handoff prefixes are controls
for resource continuity. They are not a complete six-actor collision stage.
"""
import argparse
from collections import Counter
from copy import copy
import hashlib
import json
from pathlib import Path
import subprocess

from filia_inventory import D, KK, MP, MK, mirror
from filia_reference import _Trial, _Viewport, UnsupportedTransition
from roster_fast import FastRosterReference
from roster_inventory import ROOT
from roster_reserve_tools import runner
from roster_team import Reserve
from roster_reserve import install_categories
import roster_entities as entities
import team_native_handoff


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Owner(Reserve):
    def apply_frame(self, frame, *, variant=False):
        for spawn in frame["spawns"]:
            if self.tables.arguments[2] == "annie" and spawn["child"] == 23:
                self.stars.spawn(self, spawn)
            else:
                self.omitted.append(spawn["child"])
                # The Star Power burst writes palette presentation slots
                # 9:9a..9d, never the owner gauge, role or meter.
                palette_only = self.tables.arguments[2] == "annie" and spawn["child"] == 24 and all(
                    e[1] or e[4][0] in (1, 32, 40) or e[4][0] == 9 and e[4][1] in range(0x9a, 0x9e)
                    for e in entities._expressions(self.fighter["children"][24]))
                if spawn["child"] not in self.tables.visual and not palette_only:
                    raise UnsupportedTransition(f"unmeasured Star Power visual child {spawn['child']}")
        return _Trial.apply_frame(self, dict(frame, spawns=[]), variant=variant)


def keys(right):
    result = [0]*4 + [D, 0, D|KK] + [0]*300 + [MP|MK] + [0]*249 + [MP|MK] + [0]*350
    return result if right else list(map(mirror, result))


def measure(oracle, player, right, opponent):
    n = oracle.native
    n.put(0xc5efe4, "I", 1)
    tables = [oracle.table(name) for name in ("annie", "filia", opponent)]
    for table in tables:
        table.supported = range(len(table.moves))
    ids = [{m["name"]: m["index"] for m in table.moves} for table in tables]
    x = 1200 if right else 2550
    ex = x + (1300 if right else -1300)
    a = Owner(n, tables[0], right, x, 1300, 500)
    a.configure(0, False, ids[0]["Stand"], player)
    bn, en = copy(n), copy(n)
    bn.entity += 0x20000
    en.entity += 0x40000
    b = Owner(bn, tables[1], right, x, 1300, 500)
    b.configure(1, False, ids[1]["Offscreen_Idle_Loop"], player)
    enemy = Owner(en, tables[2], not right, ex, 1300, 500)
    enemy.configure(0, False, ids[2]["Stand"], 3-player)
    for actor in (a, b):
        n.put(actor.actor+0x2d8, "I", enemy.actor)
        actor.set(0xf, 0)
        actor.set(0x10, 3750)
    n.put(enemy.actor+0x2d8, "I", a.actor)
    b.point = a.actor
    a.viewport = b.viewport = enemy.viewport = view = _Viewport(a)
    for actor in (a, b, enemy):
        actor.omitted = []
    install_categories(oracle, (a, b, enemy))
    if not getattr(oracle, "annie_star_memory", False):
        n.cpu.mem_map(entities.ACTORS, entities.STRIDE*entities.LIMIT*2)
        oracle.annie_star_memory = True
        oracle.annie_star_decks = {}
    a.stars = entities._Manager(a, 0, oracle.annie_star_decks, {"seeded"})
    active, reserve, slot, order = a, b, 0, [0, 1, 2]
    rows, handoffs = [], []
    for tick, mask in enumerate(keys(right)):
        start = len(a.path)
        view.pair(active, enemy, tick == 0)
        # The offscreen actor is outside the active camera pair, but its
        # authored exit links still read the native viewport edge result.
        view.actor(view.rider, player-1, reserve.x, reserve.y, reserve.right,
                   reserve.fighter["camera_bounds"])
        reserve.set(0x0d, view.edge(view.rider))
        reserve.set(0x1f, active.x)
        reserve.set(0x20, active.y+n.floor)
        reserve.advance(0)
        enemy.advance(0)
        active.advance(mask)
        if active.slot(0x93):
            before = a.slot(0x63)
            h = team_native_handoff.regular_tag(reserve, active, enemy, player, slot, 1-slot, order=order)
            if before != a.slot(0x63):
                raise UnsupportedTransition("tag prefix changed Star Power gauge")
            handoffs.append(dict(tick=tick, gauge=before, **h))
            order, slot = h["order"], 1-slot
            active, reserve = reserve, active
        a.stars.tick(lambda: None)
        rows.append(dict(tick=tick, active=slot, move=a.current, selections=a.path[start:],
                         gauge=a.slot(0x63), role=a.slot(0x1b), meter=active.slot(0x42),
                         managers=len(a.stars.children), manager_clock=[c.current for c in a.stars.children]))
    confirmed = (any(237 in r["selections"] for r in rows[:100])
                 and a.stars.created == [23]
                 and [(h["old_slot"], h["new_slot"]) for h in handoffs] == [(0, 1), (1, 0)]
                 and all(h["gauge"] > 0 for h in handoffs)
                 and all(r["gauge"] > 0 and r["managers"] == 1 for r in rows[307:558])
                 and rows[-1]["active"] == 0 and rows[-1]["role"] == 1
                 and rows[-1]["gauge"] > 0 and rows[-1]["managers"] == 1
                 and a.current == ids[0]["Stand"])
    return dict(id=f"annie.p{player}.star.vs-{opponent}.{'r' if right else 'l'}", player=player,
                right=right, opponent=opponent, keys=keys(right), rows=rows, handoffs=handoffs,
                managers_created=a.stars.created, manager_updates=a.stars.updates,
                omitted_children=sorted(set(a.omitted+b.omitted+enemy.omitted)),
                status="confirmed" if confirmed else "unreached")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=ROOT/"build/roster-w57")
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--data", type=Path, default=ROOT/"runtime/data02")
    cli.add_argument("--exe", type=Path, default=ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT/"output/native-compare-deps")
    cli.add_argument("--limit", type=int)
    args = cli.parse_args()
    args.fast = True
    dump = args.build/"skullgirls-foit-dump.exe"
    paths = [Path(__file__), Path(team_native_handoff.__file__), Path(entities.__file__),
             ROOT/"scripts/roster_team.py", ROOT/"scripts/roster_reserve.py",
             ROOT/"scripts/filia_team.py", ROOT/"scripts/filia_reference.py",
             ROOT/"scripts/roster_reference.py", ROOT/"scripts/roster_fast.py"]
    def dependencies():
        return {**runner.dependencies(args, dump), **{p.name: sha(p) for p in paths}}
    sources = dependencies()
    oracle = FastRosterReference(args.exe, dump, args.data, args.modules)
    oracle.native.set_floor(64)
    matrix = [(p, r, o) for p in (1, 2) for r in (False, True) for o in ("annie", "filia")]
    if args.limit:
        matrix = matrix[:args.limit]
    results = []
    for player, right, opponent in matrix:
        try:
            result = measure(oracle, player, right, opponent)
        except UnsupportedTransition as exc:
            result = dict(id=f"annie.p{player}.star.vs-{opponent}.{'r' if right else 'l'}",
                          player=player, right=right, opponent=opponent, status="unsupported", reason=str(exc))
        results.append(result)
        print(result["id"], result["status"], result.get("handoffs", result.get("reason")), flush=True)
    if dependencies() != sources:
        raise ValueError("Star Power native fixture changed")
    report = dict(scope="Original legal Star Power owner/manager clocks and regular-tag handoff prefixes",
                  sources=sources, cases=len(results), full_panel=len(results)==8,
                  counts=Counter(r["status"] for r in results), ticks=sum(len(r.get("rows", [])) for r in results),
                  results=results)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out/"report.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    return int(any(r["status"] != "confirmed" for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
