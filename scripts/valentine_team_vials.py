"""Original vial loading, regular-tag continuity and syringe initializer controls.

Actors retain their original memory through the authored tag requests. Child
initializers execute in x86; projectile contacts and presentation are outside
this owner-resource control and must be established separately.
"""
import argparse
from collections import Counter
from copy import copy
import hashlib
import json
from pathlib import Path
import subprocess

from filia_inventory import B, D, F, LP, MP, MK, mirror
from filia_reference import UnsupportedTransition, _Trial, _Viewport
from original_floor import bits
from roster_fast import FastRosterReference
from roster_inventory import ROOT
from roster_team import Reserve
from roster_reserve_tools import runner
import roster_entities as entities
import team_native_handoff


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def vial_flags(actor):
    values = []
    for flag in (23, 24, 25):
        condition = dict(window=1, buffer=0, flags=4, reject=None,
                         steps=[dict(directions=[9, 10, 10], buttons=[10] * 15,
                                     hold=0, invert=False,
                                     tests=[[22, True, [32, bits(flag)], [0, 0], [0, bits(1)]]])])
        values.append(int(actor.matches(condition, buffered=True)))
    return values


class Owner(Reserve):
    def apply_frame(self, frame, *, variant=False):
        for spawn in frame["spawns"]:
            index = spawn["child"]
            if self.tables.arguments[2] == "valentine" and index in (32, 33, 35):
                before = self.slot(0x63)
                self.vials.spawn(self, spawn)
                child = self.vials.children[-1]
                self.births.append(dict(owner_move=self.current, child=index, before=before,
                                        after=self.slot(0x63), child_level=child.slot(0x63)))
            elif index not in self.tables.visual or any(e[4][0] not in (1, 32) for e in spawn["script"]):
                raise UnsupportedTransition(f"unmeasured team child {index} in {self.current}")
        return _Trial.apply_frame(self, dict(frame, spawns=[]), variant=variant)


def measure(oracle, player, right, kind, level):
    n = oracle.native
    n.put(0xc5efe4, "I", 1)
    valentine, filia = oracle.table("valentine"), oracle.table("filia")
    for table in (valentine, filia):
        table.supported = range(len(table.moves))
    ids = [{m["name"]: m["index"] for m in table.moves} for table in (valentine, filia)]
    x = 1200 if right else 2550
    enemy_x = x + (1300 if right else -1300)
    a = Owner(n, valentine, right, x, 1300, 500)
    a.configure(0, False, ids[0]["Stand"], player)
    other, enemy_native = copy(n), copy(n)
    other.entity += 0x20000
    enemy_native.entity += 0x40000
    b = Owner(other, filia, right, x, 1300, 500)
    b.configure(1, False, ids[1]["Offscreen_Idle_Loop"], player)
    enemy = Owner(enemy_native, filia, not right, enemy_x, 1300, 500)
    enemy.configure(0, False, ids[1]["Stand"], 3 - player)
    for actor in (a, b):
        n.put(actor.actor + 0x2d8, "I", enemy.actor)
        actor.set(0xf, 0)
        actor.set(0x10, 3750)
    n.put(enemy.actor + 0x2d8, "I", a.actor)
    b.point = a.actor
    view = _Viewport(a)
    a.viewport = b.viewport = view
    if not getattr(oracle, "_vial_actor_memory", False):
        n.cpu.mem_map(entities.ACTORS, entities.STRIDE * entities.LIMIT)
        oracle._vial_actor_memory = True
    a.vials = entities._Manager(a, 0, oracle.vial_decks, {"seeded"})
    for actor in (a, b, enemy):
        actor.births = []
    keys = [0] * 4
    for _ in range(level):
        keys += [D, D | B, B | (LP << kind)] + [0] * 110
    first_tag = len(keys)
    keys += [MP | MK] + [0] * 249 + [MP | MK] + [0] * 280
    toss = len(keys)
    keys += [D, D | F, F | LP] + [LP] * 40 + [0] * 110
    if not right:
        keys = list(map(mirror, keys))
    active, reserve, slot, order = a, b, 0, [0, 1, 2]
    rows, handoffs = [], []
    loaded = None
    for tick, key in enumerate(keys):
        view.pair(active, enemy, tick == 0)
        reserve.set(0x1f, active.x)
        reserve.set(0x20, active.y + n.floor)
        reserve.advance(0)
        enemy.advance(0)
        active.advance(key)
        if tick == first_tag - 1:
            loaded = dict(level=a.slot(0x63), flags=vial_flags(a), move=a.current)
        if active.slot(0x93):
            before = dict(level=a.slot(0x63), flags=vial_flags(a))
            result = team_native_handoff.regular_tag(reserve, active, enemy, player,
                                                      slot, 1 - slot, order=order)
            after = dict(level=a.slot(0x63), flags=vial_flags(a))
            if before != after:
                raise UnsupportedTransition("original tag changed loaded vial resources")
            handoffs.append(dict(tick=tick, resource=before, **result))
            order, slot = result["order"], 1 - slot
            active, reserve = reserve, active
        rows.append(dict(tick=tick, active=slot, move=a.current, level=a.slot(0x63), point=a.slot(0x1b)))
    expected_flags = [int(i == kind) for i in range(3)]
    syringes = [birth for birth in a.births if birth["child"] == 35]
    confirmed = (loaded == dict(level=level, flags=expected_flags, move=ids[0]["Stand"])
                 and [(h["old_slot"], h["new_slot"]) for h in handoffs] == [(0, 1), (1, 0)]
                 and all(h["resource"] == dict(level=level, flags=expected_flags) for h in handoffs)
                 and all(row["level"] == level for row in rows if row["active"] == 1)
                 and len(syringes) == 1 and syringes[0]["child_level"] == level
                 and a.slot(0x63) == 0 and vial_flags(a) == [0, 0, 0]
                 and a.current == ids[0]["Stand"])
    return dict(id=f"valentine.p{player}.vial-{kind}-level-{level}.{'r' if right else 'l'}",
                player=player, right=right, kind=kind, level=level, keys=keys,
                loaded=loaded, toss_tick=toss, handoffs=handoffs, births=a.births,
                rows=rows, final_flags=vial_flags(a), confirmed=confirmed,
                status="confirmed" if confirmed else "unreached")


def validate_original(report, sources, *, full=True):
    if report["sources"] != sources:
        raise ValueError("Original vial/team dependencies changed")
    rows = report["results"]
    matrix = {(r["player"], r["right"], r["kind"], r["level"]) for r in rows}
    expected = {(p, right, kind, level) for p in (1, 2) for right in (False, True)
                for kind in range(3) for level in (1, 2, 3)}
    if (report["cases"] != len(rows) or len(matrix) != len(rows) or not matrix <= expected
            or full and matrix != expected or report["full_panel"] != (matrix == expected)
            or Counter(r["status"] for r in rows) != report["counts"]
            or report["ticks"] != sum(len(r.get("rows", [])) for r in rows)):
        raise ValueError("Incomplete or inconsistent vial/team original panel")
    for r in rows:
        if r["status"] != "confirmed":
            continue
        level, kind = r["level"], r["kind"]
        flags = [int(i == kind) for i in range(3)]
        resource = dict(level=level, flags=flags)
        handoffs, births, frames = r["handoffs"], r["births"], r["rows"]
        if (not r["confirmed"] or r["loaded"] != dict(resource, move=20)
                or [(h["old_slot"], h["new_slot"]) for h in handoffs] != [(0, 1), (1, 0)]
                or any(h["resource"] != resource for h in handoffs)
                or len(frames) != len(r["keys"]) or [f["tick"] for f in frames] != list(range(len(frames)))
                or any(f["level"] != level for f in frames if f["active"] == 1)
                or frames[-1]["level"] != 0 or frames[-1]["move"] != 20
                or r["final_flags"] != [0, 0, 0]
                or [b["child"] for b in births] != [32, 33] * level + [35]
                or [(b["before"], b["after"]) for b in births if b["child"] == 33]
                    != [(n, n+1) for n in range(level)]
                or births[-1] != dict(owner_move=176, child=35, before=level, after=0, child_level=level)):
            raise ValueError("Unconfirmed legal vial/tag outcome " + r["id"])
    return rows


def compare_host(original, log, exit_code):
    rows = {}
    for line in log.splitlines():
        if not line.startswith("VIAL_TEAM "):
            continue
        fields = line.split()
        if len(fields) != 13:
            raise ValueError("Malformed host vial observation")
        player, right, kind, level = map(int, fields[1:5])
        key = (player, bool(right), kind, level)
        if right not in (0, 1) or key in rows:
            raise ValueError("Duplicate or invalid host vial observation")
        values = list(map(float, fields[5:11]))
        row = dict(loaded=values[0], loaded_flags=values[1], returned=values[2],
                   returned_flags=values[3], consumed=values[4], final_flags=values[5],
                   confirmed=int(fields[11]), host_ticks=int(fields[12]))
        rows[key] = row
    results = []
    for r in original:
        key = (r["player"], r["right"], r["kind"], r["level"])
        if key not in rows:
            results.append(dict(id=r["id"], status="error", reason="missing legal host round trip"))
            continue
        actual = rows.pop(key)
        if r["status"] != "confirmed":
            results.append(dict(id=r["id"], status=r["status"], host=actual,
                                reason=r.get("reason", "original outcome unconfirmed")))
            continue
        level, flag = r["level"], 1 << r["kind"]
        expected = dict(loaded=level, loaded_flags=flag, returned=level, returned_flags=flag,
                        consumed=0, final_flags=0)
        differences = {k: [value, actual[k]] for k, value in expected.items() if actual[k] != value}
        if actual["confirmed"] != int(not differences) or actual["host_ticks"] <= 0:
            raise ValueError("Inconsistent host vial outcome grade")
        results.append(dict(id=r["id"], status="different" if differences else "matched",
                            differences=differences, host=actual))
    if rows:
        raise ValueError("Unexpected host vial inputs")
    if exit_code not in (0, 1, 2) or exit_code == 0 and any(r["status"] != "matched" for r in results):
        raise ValueError("Host exit and observed vial outcomes disagree")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / "build/roster-w57")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--reference", type=Path, help="Pinned original report; no new native run")
    parser.add_argument("--host", type=Path, help="Standalone legal-input vial team observer")
    args = parser.parse_args()
    args.fast = True
    dump = args.build / "skullgirls-foit-dump.exe"
    paths = [Path(__file__), Path(team_native_handoff.__file__), Path(entities.__file__),
             ROOT / "scripts/roster_team.py", ROOT / "scripts/filia_team.py",
             ROOT / "scripts/filia_reference.py", ROOT / "scripts/roster_reference.py",
             ROOT / "scripts/roster_fast.py"]
    def dependencies():
        return {**runner.dependencies(args, dump), **{path.name: sha(path) for path in paths}}
    sources = dependencies()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.reference:
        report = json.loads(args.reference.read_bytes())
        results = validate_original(report, sources)
    else:
        oracle = FastRosterReference(args.exe, dump, args.data, args.modules)
        oracle.native.set_floor(64)
        oracle.vial_decks = {}
    panel = [(player, right, kind, level) for player in (1, 2) for right in (False, True)
             for kind in range(3) for level in (1, 2, 3)]
    if args.limit:
        panel = panel[:args.limit]
    results = [] if not args.reference else results
    for player, right, kind, level in ([] if args.reference else panel):
        try:
            row = measure(oracle, player, right, kind, level)
        except UnsupportedTransition as exc:
            row = dict(id=f"valentine.p{player}.vial-{kind}-level-{level}.{'r' if right else 'l'}",
                       player=player, right=right, kind=kind, level=level,
                       status="unsupported", reason=str(exc))
        results.append(row)
        print(row["id"], row["status"], row.get("loaded"), row.get("births"), flush=True)
    if sources != dependencies():
        raise ValueError("Original vial/team dependencies changed")
    report = dict(scope="Original vial owner resources and regular-tag handoff controls",
                  sources=sources, cases=len(results), full_panel=len(results) == 36,
                  counts=Counter(row["status"] for row in results),
                  ticks=sum(len(row.get("rows", [])) for row in results), results=results)
    validate_original(report, sources, full=not args.limit)
    (args.out / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if args.host:
        host_hash = sha(args.host)
        run = subprocess.run([args.host, args.data], text=True, capture_output=True)
        text = run.stdout + run.stderr
        log = args.out / "host.log"
        log.write_text(text, encoding="utf-8")
        compared = compare_host(results, text, run.returncode)
        comparison = dict(scope="Legal host tag round trips and restored playback; native resource milestones",
                          original_sha256=sha(args.out / "report.json"), host_sha256=host_hash,
                          log_sha256=sha(log), exit_code=run.returncode, cases=len(compared),
                          counts=Counter(r["status"] for r in compared), results=compared)
        (args.out / "comparison.json").write_text(json.dumps(comparison, indent=2) + "\n", encoding="utf-8")
        if sha(args.host) != host_hash:
            raise ValueError("Host observer changed during comparison")
        print(comparison["counts"], len(compared), "resource milestone comparisons", flush=True)
        return int(run.returncode or any(r["status"] != "matched" for r in compared))
    return int(any(row["status"] != "confirmed" for row in results))


if __name__ == "__main__":
    raise SystemExit(main())
