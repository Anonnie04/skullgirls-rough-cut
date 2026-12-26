"""Legal Squigly charge acquisition and original regular-tag owner continuity.

The original actors remain alive across authored tag requests. These are
owner-phase and stage-handoff controls, not a six-actor collision simulation.
"""
import argparse
from collections import Counter
from copy import copy
import hashlib
import json
from pathlib import Path
import subprocess

from filia_inventory import D, F, LP, MP, LK, MK, mirror
from filia_reference import UnsupportedTransition, _Trial, _Viewport
from original_floor import bits
from roster_fast import FastRosterReference
from roster_inventory import ROOT
from roster_reserve_tools import runner
from roster_team import Reserve
import roster_entities as entities
import team_native_handoff


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def flags(actor):
    value = 0
    for offset, flag in enumerate((15, 16, 30)):
        condition = dict(window=1, buffer=0, flags=4, reject=None,
                         steps=[dict(directions=[9, 10, 10], buttons=[10]*15,
                                     hold=0, invert=False,
                                     tests=[[22, True, [32, bits(flag)], [0, 0], [0, bits(1)]]])])
        value |= int(actor.matches(condition, buffered=True)) << offset
    return value


class Owner(Reserve):
    def apply_frame(self, frame, *, variant=False):
        for spawn in frame["spawns"]:
            if self.tables.arguments[2] == "squigly" and spawn["child"] == 56:
                self.flames.spawn(self, spawn)
                continue
            self.omitted.append(spawn["child"])
            if (spawn["child"] not in self.tables.visual
                    or any(e[4][0] not in (1, 32) for e in spawn["script"])):
                raise UnsupportedTransition(f"interactive charge/tag child {spawn['child']} in move {self.current} outside owner control")
        return _Trial.apply_frame(self, dict(frame, spawns=[]), variant=variant)


def resource(actor):
    return dict(flags=flags(actor), dragon_counter=actor.slot(0x63), whip_counter=actor.slot(0x64))


def charge_keys(kind):
    keys = [0]*(100 if not kind else 4)
    for bit, button, cancel in ((1, LP, MP), (2, LK, MK)):
        if kind & bit:
            keys += [D, D|F, F|button] + [button]*180 + [button|cancel] + [0]*100
    return keys


def roundtrip_keys(kind, right):
    keys = charge_keys(kind) + [MP|MK] + [0]*249 + [MP|MK] + [0]*280
    return keys if right else list(map(mirror, keys))


def measure(oracle, player, right, kind):
    n = oracle.native
    n.put(0xc5efe4, "I", 1)
    squigly, filia = oracle.table("squigly"), oracle.table("filia")
    for table in (squigly, filia):
        table.supported = range(len(table.moves))
    ids = [{m["name"]: m["index"] for m in t.moves} for t in (squigly, filia)]
    x = 1200 if right else 2550
    enemy_x = x + (1300 if right else -1300)
    a = Owner(n, squigly, right, x, 1300, 500)
    a.configure(0, False, ids[0]["Stand"], player)
    other, enemy_native = copy(n), copy(n)
    other.entity += 0x20000
    enemy_native.entity += 0x40000
    b = Owner(other, filia, right, x, 1300, 500)
    b.configure(1, False, ids[1]["Offscreen_Idle_Loop"], player)
    enemy = Owner(enemy_native, filia, not right, enemy_x, 1300, 500)
    enemy.configure(0, False, ids[1]["Stand"], 3-player)
    for actor in (a, b):
        n.put(actor.actor+0x2d8, "I", enemy.actor)
        actor.set(0xf, 0)
        actor.set(0x10, 3750)
    n.put(enemy.actor+0x2d8, "I", a.actor)
    b.point = a.actor
    view = _Viewport(a)
    a.viewport = b.viewport = view
    for actor in (a, b, enemy):
        actor.omitted = []
    if not getattr(oracle, "_squigly_child_memory", False):
        n.cpu.mem_map(entities.ACTORS, entities.STRIDE*entities.LIMIT*2)
        oracle._squigly_child_memory = True
        oracle.squigly_decks = {}
    a.flames = entities._Manager(a, 0, oracle.squigly_decks, {"seeded"})
    first_tag = len(charge_keys(kind))
    keys = roundtrip_keys(kind, right)
    active, reserve, slot, order = a, b, 0, [0, 1, 2]
    loaded = None
    rows, handoffs = [], []
    for tick, key in enumerate(keys):
        view.pair(active, enemy, tick == 0)
        reserve.set(0x1f, active.x)
        reserve.set(0x20, active.y+n.floor)
        reserve.advance(0)
        enemy.advance(0)
        active.advance(key)
        a.flames.tick(lambda: None)
        if tick == first_tag-1:
            loaded = dict(move=a.current, **resource(a))
        if active.slot(0x93):
            before = resource(a)
            result = team_native_handoff.regular_tag(reserve, active, enemy, player,
                                                     slot, 1-slot, order=order)
            after = resource(a)
            if before != after:
                raise UnsupportedTransition("original regular-tag prefix changed charge resources")
            handoffs.append(dict(tick=tick, resource=before, **result))
            order, slot = result["order"], 1-slot
            active, reserve = reserve, active
        rows.append(dict(tick=tick, active=slot, move=a.current, point=a.slot(0x1b), **resource(a)))
    expected = dict(flags=kind, dragon_counter=40 if kind & 1 else 0, whip_counter=40 if kind & 2 else 0)
    confirmed = (loaded == dict(move=ids[0]["Stand"], **expected)
                 and [(h["old_slot"], h["new_slot"]) for h in handoffs] == [(0, 1), (1, 0)]
                 and all(h["resource"] == expected for h in handoffs)
                 and all({k: r[k] for k in expected} == expected for r in rows[first_tag:])
                 and a.current == ids[0]["Stand"] and resource(a) == expected)
    return dict(id=f"squigly.p{player}.charge-{kind}.{'r' if right else 'l'}", player=player,
                right=right, kind=kind, keys=keys, loaded=loaded, first_tag=first_tag,
                handoffs=handoffs, rows=rows, final=resource(a), confirmed=confirmed,
                flame_children=a.flames.created, flame_updates=a.flames.updates,
                omitted_children=sorted(set(a.omitted+b.omitted+enemy.omitted)),
                status="confirmed" if confirmed else "unreached")


def validate_original(report, sources, *, full=True):
    if report["sources"] != sources:
        raise ValueError("Changed original charge/tag dependencies")
    rows = report["results"]
    expected = {(p, r, k) for p in (1, 2) for r in (False, True) for k in range(4)}
    actual = {(r["player"], r["right"], r["kind"]) for r in rows}
    if (len(actual) != len(rows) or not actual <= expected or full and actual != expected
            or report["full_panel"] != (actual == expected) or report["cases"] != len(rows)
            or report["counts"] != Counter(r["status"] for r in rows)
            or report["ticks"] != sum(len(r.get("rows", [])) for r in rows)):
        raise ValueError("Incomplete charge/tag matrix")
    for r in rows:
        if r["status"] != "confirmed":
            continue
        expected_resource = dict(flags=r["kind"], dragon_counter=40 if r["kind"] & 1 else 0,
                                 whip_counter=40 if r["kind"] & 2 else 0)
        frames = r["rows"]
        if (not r["confirmed"] or r["loaded"] != dict(move=21, **expected_resource)
                or r["keys"] != roundtrip_keys(r["kind"], r["right"])
                or r["first_tag"] != len(charge_keys(r["kind"]))
                or len(frames) != len(r["keys"])
                or [f["tick"] for f in frames] != list(range(len(frames)))
                or [(h["old_slot"], h["new_slot"]) for h in r["handoffs"]] != [(0, 1), (1, 0)]
                or any(h["resource"] != expected_resource for h in r["handoffs"])
                or any({k: f[k] for k in expected_resource} != expected_resource
                       for f in frames[r["first_tag"]:])
                or {k: frames[0][k] for k in expected_resource}
                    != dict(flags=0, dragon_counter=0, whip_counter=0)
                or bool(r["flame_children"]) != bool(r["kind"] & 1)
                or any(child != 56 for child in r["flame_children"])
                or r["flame_updates"] < len(r["flame_children"])
                or frames[-1]["active"] != 0 or frames[-1]["move"] != 21
                or r["final"] != expected_resource):
            raise ValueError("Unconfirmed legal charge round trip " + r["id"])
    return rows


def compare_host(original, text, exit_code):
    actual = {}
    for line in text.splitlines():
        if not line.startswith("CHARGE_TEAM "):
            continue
        values = line.split()
        if len(values) != 13:
            raise ValueError("Malformed host charge milestone")
        player, right, kind = map(int, values[1:4])
        key = (player, bool(right), kind)
        if right not in (0, 1) or key in actual:
            raise ValueError("Duplicate host charge milestone")
        actual[key] = dict(loaded_flags=float(values[4]), loaded_dragon=float(values[5]),
                           loaded_whip=float(values[6]), returned_flags=float(values[7]),
                           returned_dragon=float(values[8]), returned_whip=float(values[9]),
                           confirmed=int(values[10]), restored=int(values[11]), ticks=int(values[12]))
    results = []
    for r in original:
        value = actual.pop((r["player"], r["right"], r["kind"]), None)
        if value is None:
            results.append(dict(id=r["id"], status="error", reason="Missing recovered host round trip"))
            continue
        if r["status"] != "confirmed":
            results.append(dict(id=r["id"], status=r["status"], host=value))
            continue
        expected = dict(loaded_flags=r["loaded"]["flags"], loaded_dragon=r["loaded"]["dragon_counter"],
                        loaded_whip=r["loaded"]["whip_counter"], returned_flags=r["final"]["flags"],
                        returned_dragon=r["final"]["dragon_counter"], returned_whip=r["final"]["whip_counter"])
        diff = {k: [v, value[k]] for k, v in expected.items() if value[k] != v}
        if (value["confirmed"] != int(not diff) or value["restored"] != 1 or value["ticks"] <= 0):
            raise ValueError("Inconsistent host charge/restoration grade")
        results.append(dict(id=r["id"], status="different" if diff else "matched",
                            differences=diff, host=value))
    if actual or exit_code not in (0, 1, 2):
        raise ValueError("Unexpected host charge input or exit")
    if exit_code == 0 and any(r["status"] != "matched" for r in results):
        raise ValueError("Host success exit disagrees with charge outcomes")
    return results


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=ROOT/"build/roster-w57")
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--data", type=Path, default=ROOT/"runtime/data02")
    cli.add_argument("--exe", type=Path, default=ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT/"output/native-compare-deps")
    cli.add_argument("--limit", type=int)
    cli.add_argument("--reference", type=Path)
    cli.add_argument("--host", type=Path)
    cli.add_argument("--host-manifest", type=Path, help="Record the frozen source/lib input manifest")
    args = cli.parse_args()
    args.fast = True
    dump = args.build/"skullgirls-foit-dump.exe"
    paths = [Path(__file__), Path(team_native_handoff.__file__), Path(entities.__file__), ROOT/"scripts/roster_team.py",
             ROOT/"scripts/filia_team.py", ROOT/"scripts/filia_reference.py",
             ROOT/"scripts/roster_reference.py", ROOT/"scripts/roster_fast.py"]
    def dependencies():
        return {**runner.dependencies(args, dump), **{p.name: sha(p) for p in paths}}
    sources = dependencies()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.reference:
        report = json.loads(args.reference.read_bytes())
        results = validate_original(report, sources)
    else:
        oracle = FastRosterReference(args.exe, dump, args.data, args.modules)
        oracle.native.set_floor(64)
        matrix = [(p, r, k) for p in (1, 2) for r in (False, True) for k in range(4)]
        if args.limit:
            matrix = matrix[:args.limit]
        results = []
        for player, right, kind in matrix:
            try:
                row = measure(oracle, player, right, kind)
            except UnsupportedTransition as exc:
                row = dict(id=f"squigly.p{player}.charge-{kind}.{'r' if right else 'l'}", player=player,
                           right=right, kind=kind, status="unsupported", reason=str(exc))
            results.append(row)
            print(row["id"], row["status"], row.get("loaded"), row.get("final"), flush=True)
        report = dict(scope="Original Squigly owner charges and regular-tag handoff controls",
                      sources=sources, cases=len(results), full_panel=len(results)==16,
                      counts=Counter(r["status"] for r in results),
                      ticks=sum(len(r.get("rows", [])) for r in results), results=results)
        validate_original(report, sources, full=not args.limit)
    if sources != dependencies():
        raise ValueError("Original charge dependencies changed during measurement")
    output = args.out/"report.json"
    output.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    if args.host:
        host_hash = sha(args.host)
        run = subprocess.run([args.host, args.data], text=True, capture_output=True)
        text = run.stdout+run.stderr
        log = args.out/"host.log"
        log.write_text(text, encoding="utf-8")
        compared = compare_host(results, text, run.returncode)
        comparison = dict(scope="Legal recovered host tag round trips; original charge milestones",
                          original_sha256=sha(output), host_sha256=host_hash, log_sha256=sha(log),
                          exit_code=run.returncode, cases=len(compared),
                          counts=Counter(r["status"] for r in compared), results=compared)
        if args.host_manifest:
            comparison["host_manifest_sha256"] = sha(args.host_manifest)
        (args.out/"comparison.json").write_text(json.dumps(comparison, indent=2)+"\n", encoding="utf-8")
        if sha(args.host) != host_hash:
            raise ValueError("Host charge observer changed")
        print(comparison["counts"], len(compared), "charge milestone comparisons")
        return int(run.returncode or any(r["status"] != "matched" for r in compared))
    return int(any(r["status"] != "confirmed" for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
