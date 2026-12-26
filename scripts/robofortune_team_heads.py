"""Earn Robo-Fortune Headrone slots, tag out and back, then request Ram.

This observer retains the real owner and child actors. It exercises the
original regular-tag prefix rather than reconstructing a successful tag.
"""
import argparse
from collections import Counter
from copy import copy
import hashlib
import json
from pathlib import Path
import struct
import subprocess

from filia_inventory import B, D, HK, LK, MP, MK, mirror
from filia_reference import UnsupportedTransition, _Trial, _Viewport
from roster_fast import FastRosterReference
from roster_inventory import ROOT
from roster_reserve_tools import runner
from roster_team import Reserve
import roster_spawn_scene as children
import team_native_handoff


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def keys_for(heads, right=True):
    # An unprepared reserve has not completed its initial offscreen
    # records after four ticks. Match the established neutral team setup
    # before the zero-head control submits its real tag request.
    keys = [0]*(100 if not heads else 4)
    for _ in range(heads):
        keys += [D | HK] + [0]*139
    first_tag = len(keys)
    keys += [MP | MK] + [0]*499
    second_tag = len(keys)
    keys += [MP | MK] + [0]*399
    spend = len(keys)+2
    keys += [D, D | B, B | LK] + [0]*899
    return (keys if right else list(map(mirror, keys))), first_tag, second_tag, spend


class Owner(Reserve):
    def apply_frame(self, frame, *, variant=False):
        for spawn in frame["spawns"]:
            if hasattr(self, "spawn_objects") and spawn["child"] in children.ROOTS["robofortune"]:
                self.spawn_objects.spawn(self, spawn)
            else:
                self.omitted.append(spawn["child"])
                if (spawn["child"] != 0xffff and
                    (spawn["child"] not in self.tables.visual or
                     any(e[4][0] not in (1, 32) for e in spawn["script"]))):
                    raise UnsupportedTransition(f"unobserved {self.tables.arguments[2]} child {spawn['child']} in move {self.current}")
        return _Trial.apply_frame(self, dict(frame, spawns=[]), variant=variant)


def resource(actor, manager):
    heads = [b for b in manager.live if b.child == 2]
    return dict(free=actor.slot(0x6a), heads=len(heads),
                children=[[b.child, b.current] for b in manager.live],
                head_moves=[b.current for b in heads],
                head_owner_links=[struct.unpack("<I",b.native.cpu.mem_read(b.actor+0x2d4,4))[0] == actor.actor
                                  for b in heads])


def original_problem(row):
    count = row["heads"]
    frames = row["rows"]
    if row.get("reason") or len(frames) != len(row["keys"]):
        return "Incomplete original execution"
    expected = dict(free=4-count, heads=count)
    for label in ("loaded", "returned"):
        value = row[label]
        if value is None or value["move"] != 21 or any(value[k] != v for k,v in expected.items()):
            return "Original did not recover with earned heads at " + label
    if [(h["old_slot"], h["new_slot"]) for h in row["handoffs"]] != [(0,1),(1,0)]:
        return "Original did not perform both regular tags"
    if any(any(h["resource"][k] != v for k,v in expected.items()) for h in row["handoffs"]):
        return "Original tag handoff changed the head resource"
    if any(any(f[k] != v for k,v in expected.items()) for f in frames[row["first_tag"]:row["spend"]]):
        return "Original head resources did not persist between commands"
    if any(not all(f["head_owner_links"]) for f in frames):
        return "A native Headrone changed its real owner pointer"
    final = dict(free=4-max(0,count-1), heads=max(0,count-1))
    if frames[-1]["active"] != 0 or frames[-1]["move"] != 21 or any(row["final"][k] != v for k,v in final.items()):
        return "Original spend did not recover and reclaim its head slot"
    if count:
        if not any(e[0] == row["spend"] and e[1] and e[3] == 169 for e in row["selections"]):
            return "Original did not select Ram from the actual kick command"
        if not any(14 in f["head_moves"] for f in frames[row["spend"]:]) or len(row["contacts"]) != 1:
            return "Original Ram did not reach its child branch and single contact"
    elif any(f["heads"] for f in frames) or row["contacts"]:
        return "Zero-head control created a head or contact"
    return None


def matrix():
    return [(p, r, h, o) for h in (1, 3, 0) for o in ("robofortune", "filia")
            for p in (1, 2) for r in (False, True)]


def validate_original(report, sources, *, full=True):
    if report["sources"] != sources:
        raise ValueError("Changed scoped original dependencies")
    rows = report["results"]
    observed = [(r["player"],r["right"],r["heads"],r["opponent"]) for r in rows]
    if (len(set(observed)) != len(rows) or not set(observed) <= set(matrix()) or
        full and observed != matrix() or report["cases"] != len(rows) or
        report["full_panel"] != (observed == matrix()) or
        report["counts"] != Counter(r["status"] for r in rows) or
        report["ticks"] != sum(len(r["rows"]) for r in rows)):
        raise ValueError("Incomplete or reordered Headrone assignment matrix")
    for row in rows:
        keys, first, second, spend = keys_for(row["heads"],row["right"])
        if (row["keys"] != keys or (row["first_tag"],row["second_tag"],row["spend"]) != (first,second,spend) or
            [f["tick"] for f in row["rows"]] != list(range(len(row["rows"])))):
            raise ValueError("Changed Headrone input or incomplete original timeline")
        if row["status"] in ("confirmed", "confirmed_control"):
            problem = original_problem(row)
            if problem or row["status"] != ("confirmed" if row["heads"] else "confirmed_control"):
                raise ValueError(problem or "Invalid original control grade")
    return rows


def parse_host(text):
    actual = {}
    current = None
    for line in text.splitlines():
        values = line.split()
        if not values: continue
        if values[0] == "RHEAD_BEGIN":
            if current is not None or len(values)!=5 or values[1] in actual:
                raise ValueError("Malformed host trace header")
            current=values[1]
            actual[current]=dict(length=int(values[2]), restore=int(values[3]), differences=int(values[4]), rows=[])
        elif values[0] == "RHEAD":
            if current is None or len(values)!=9: raise ValueError("Malformed host resource row")
            tick,active,complete,move,free,heads,branches,checksum=map(float,values[1:])
            actual[current]["rows"].append(dict(tick=int(tick),active=int(active),complete=int(complete),
                move=int(move),free=free,heads=int(heads),branches=int(branches),checksum=values[-1]))
        elif values[0] == "RHEAD_END":
            if len(values)!=2 or values[1]!=current: raise ValueError("Malformed host trace end")
            current=None
        else: raise ValueError("Unexpected host output: "+line)
    if current is not None: raise ValueError("Incomplete host resource trace")
    return actual


def compare_host(original, text, exit_code):
    actual = parse_host(text)
    results = []
    for row in original:
        host = actual.pop(row["id"],None)
        if host is None:
            results.append(dict(id=row["id"],status="error",reason="Missing host trace"));continue
        frames = host["rows"]
        if (host["length"]!=len(row["keys"]) or len(frames)!=host["length"] or
            host["restore"]!=row["first_tag"] or host["differences"] or
            [f["tick"] for f in frames]!=list(range(len(frames)))):
            raise ValueError("Incomplete or differing restored host trace")
        if row["status"] not in ("confirmed","confirmed_control"):
            results.append(dict(id=row["id"],status=row["status"],reason=row.get("reason")));continue
        first = None
        for native,observed in zip(row["rows"],frames,strict=True):
            delta={k:[native[k],observed[k]] for k in ("free","heads") if native[k]!=observed[k]}
            if delta:
                first=dict(tick=native["tick"],fields=delta);break
        for tick in (row["first_tag"]-1,row["spend"]-3,len(frames)-1):
            if frames[tick]["active"]!=0 or frames[tick]["move"]!=21 or not frames[tick]["complete"]:
                first=first or dict(tick=tick,reason="Host did not fully recover at the resource milestone")
        if row["heads"] and not any(f["branches"]&(1<<14) for f in frames[row["spend"]:]):
            first=first or dict(tick=row["spend"],reason="Host Ram child branch was not observed")
        results.append(dict(id=row["id"],status="different" if first else "matched",
                            original_grade=row["status"],first=first,checked=len(frames),
                            restored=len(frames)-host["restore"],rollback_differences=host["differences"]))
    if actual or exit_code not in (0,1): raise ValueError("Unexpected host inputs or exit")
    return results


def measure(oracle, player, right, count, opponent):
    n = oracle.native
    n.put(0xc5efe4, "I", 1)
    robo, filia, enemy_table = [oracle.table(name) for name in ("robofortune", "filia", opponent)]
    for table in (robo, filia, enemy_table):
        table.supported = range(len(table.moves))
    ids = [{m["name"]: m["index"] for m in t.moves} for t in (robo, filia, enemy_table)]
    x = 1200 if right else 2550
    a = Owner(n, robo, right, x, 1300, 500)
    a.configure(0, False, ids[0]["Stand"], player)
    other, enemy_native = copy(n), copy(n)
    other.entity += 0x20000
    enemy_native.entity += 0x40000
    b = Owner(other, filia, right, x, 1300, 500)
    b.configure(1, False, ids[1]["Offscreen_Idle_Loop"], player)
    enemy = Owner(enemy_native, enemy_table, not right, x+(1300 if right else -1300), 1300, 500)
    enemy.configure(0, False, ids[2]["Stand"], 3-player)
    for actor in (a, b):
        n.put(actor.actor+0x2d8, "I", enemy.actor)
        actor.set(0xf, 0)
        actor.set(0x10, 3750)
    n.put(enemy.actor+0x2d8, "I", a.actor)
    b.point = a.actor
    view = _Viewport(a)
    a.viewport = b.viewport = enemy.viewport = view
    for actor in (a, b, enemy):
        actor.omitted = []
    if not hasattr(oracle, "robo_team_decks"):
        n.cpu.mem_map(children.BASE, children.entities.STRIDE*2*children.LIMIT)
        oracle.robo_team_decks = {}
    pair = (a, enemy) if player == 1 else (enemy, a)
    manager = a.spawn_objects = children._Objects(oracle.collision, pair, player-1,
                                                oracle.robo_team_decks, {"seeded"})
    enemy.body = oracle.collision.body(enemy)
    keys, first_tag, second_tag, spend = keys_for(count, right)
    active, reserve, slot, order = a, b, 0, [0, 1, 2]
    rows, handoffs, events = [], [], []
    for actor in (a, b):
        selected = actor.select
        def select(actor=actor, selected=selected):
            before = actor.current
            result = selected()
            if actor.current != before:
                events.append([len(rows), actor is a, before, actor.current])
            return result
        actor.select = select
    loaded = returned = None
    contacts = []
    try:
        for tick, key in enumerate(keys):
            view.pair(active, enemy, tick == 0)
            reserve.set(0x1f, active.x)
            reserve.set(0x20, active.y+n.floor)
            reserve.advance(0)
            if enemy.slot(0x34) > 0:
                oracle.collision.freeze(enemy, 0)
            else:
                enemy.advance(0)
            if active.slot(0x34) > 0:
                oracle.collision.freeze(active, key)
            else:
                active.advance(key)
            oracle.collision.tick_stun(active)
            oracle.collision.tick_stun(enemy)
            manager.advance()
            before_contact = manager.hits, manager.blocks
            manager.contacts()
            if manager.pending:
                raise UnsupportedTransition("Child contact waiting for original point order")
            if before_contact != (manager.hits, manager.blocks):
                contacts.append(dict(tick=tick, hits=manager.hits, blocks=manager.blocks,
                                     life=enemy.slot(0x40)))
            manager.served = False
            manager.frozen = a.slot(0x34) > 0
            if tick == first_tag-1:
                loaded = dict(move=a.current, **resource(a, manager))
            if tick == spend-3:
                returned = dict(move=a.current, **resource(a, manager))
            if active.slot(0x93):
                before = resource(a, manager)
                result = team_native_handoff.regular_tag(reserve, active, enemy, player,
                                                         slot, 1-slot, order=order)
                if before != resource(a, manager):
                    raise UnsupportedTransition("Original tag prefix changed Headrone resources")
                handoffs.append(dict(tick=tick, resource=before, **result))
                order, slot = result["order"], 1-slot
                active, reserve = reserve, active
            rows.append(dict(tick=tick, active=slot, move=a.current, point=a.slot(0x1b), **resource(a, manager)))
    except Exception as exc:
        return dict(id=f"robofortune.vs-{opponent}.p{player}.heads-{count}.{'r' if right else 'l'}",
                    player=player, right=right, heads=count, opponent=opponent, keys=keys,
                    first_tag=first_tag, second_tag=second_tag, spend=spend, loaded=loaded,
                    returned=returned, handoffs=handoffs, rows=rows, selections=events, contacts=contacts,
                    status="unsupported", reason=type(exc).__name__+": "+str(exc))
    return dict(id=f"robofortune.vs-{opponent}.p{player}.heads-{count}.{'r' if right else 'l'}",
                player=player, right=right, heads=count, opponent=opponent, keys=keys,
                first_tag=first_tag, second_tag=second_tag, spend=spend, loaded=loaded,
                returned=returned, handoffs=handoffs, rows=rows, selections=events, contacts=contacts,
                final=resource(a, manager), omitted_children=sorted(set(a.omitted+b.omitted+enemy.omitted)),
                status="observed")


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
    cli.add_argument("--host-manifest", type=Path)
    cli.add_argument("--verify-only", action="store_true")
    args = cli.parse_args()
    args.fast = True
    dump = args.build/"skullgirls-foit-dump.exe"
    sources = runner.dependencies(args, dump, "robofortune")
    for p in (Path(__file__), Path(team_native_handoff.__file__), Path(children.__file__),
              ROOT/"scripts/roster_team.py", ROOT/"scripts/filia_team.py"):
        sources[p.name] = sha(p)
    args.out.mkdir(parents=True, exist_ok=True)
    cohort = matrix()
    if args.limit:
        cohort = cohort[:args.limit]
    results = []
    if args.reference or args.verify_only:
        report = json.loads((args.reference or args.out/"report.json").read_bytes())
        results = validate_original(report,sources,full=not args.limit)
    else:
        oracle = FastRosterReference(args.exe, dump, args.data, args.modules)
        oracle.native.set_floor(64)
        for player, right, count, opponent in cohort:
            row = measure(oracle, player, right, count, opponent)
            if row["status"] != "unsupported":
                problem = original_problem(row)
                row["status"] = "unreached" if problem else "confirmed" if count else "confirmed_control"
                if problem: row["reason"] = problem
            results.append(row)
            print(row["id"], row["status"], row.get("reason"), row.get("loaded"), row.get("returned"), row.get("final"), flush=True)
            report = dict(scope="Original owner and child clocks through regular tag, including original child contacts",
                          sources=sources, cases=len(results), full_panel=len(results)==24,
                          counts=Counter(r["status"] for r in results),
                          ticks=sum(len(r["rows"]) for r in results), results=results)
            (args.out/"report.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
        validate_original(report,sources,full=not args.limit)
    if args.host:
        host_hash=sha(args.host)
        if args.verify_only:
            text=(args.out/"host.log").read_text(encoding="utf-8")
            saved=json.loads((args.out/"comparison.json").read_bytes())
            if saved["host_sha256"]!=host_hash or saved["log_sha256"]!=sha(args.out/"host.log"):
                raise ValueError("Changed host binary or saved output")
            code=saved["exit_code"]
        else:
            requests=[]
            for row in results:
                requests.append(" ".join(map(str,[row["id"],row["player"],int(row["right"]),row["opponent"],
                    row["heads"],row["first_tag"],len(row["keys"]),*row["keys"]]))+"\n")
            run=subprocess.run([args.host,args.data],input="".join(requests),text=True,capture_output=True,timeout=900)
            text=run.stdout;code=run.returncode
            (args.out/"host.log").write_text(text,encoding="utf-8")
            (args.out/"host.stderr").write_text(run.stderr,encoding="utf-8")
        compared=compare_host(results,text,code)
        comparison=dict(original_sha256=sha(args.reference or args.out/"report.json"),host_sha256=host_hash,
            log_sha256=sha(args.out/"host.log"),exit_code=code,cases=len(compared),
            counts=Counter(r["status"] for r in compared),checked=sum(r.get("checked",0) for r in compared),
            restored=sum(r.get("restored",0) for r in compared),results=compared)
        if args.host_manifest:comparison["host_manifest_sha256"]=sha(args.host_manifest)
        if args.verify_only:
            if comparison!=saved:raise ValueError("Altered saved comparison")
        else:
            (args.out/"comparison.json").write_text(json.dumps(comparison,indent=2)+"\n",encoding="utf-8")
        if sha(args.host)!=host_hash:raise ValueError("Host observer changed during playback")
        print(comparison["counts"],comparison["checked"],comparison["restored"],flush=True)
        return int(any(r["status"]!="matched" for r in compared))
    return int(any(r["status"] not in ("confirmed","confirmed_control") for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
