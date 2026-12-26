"""Marie Dust Bunny clocks through legal regular tags and recovered actions.

The scoped original probe retains owner and child objects through original
stage handoffs. Ordinary and restored host timelines are independent. Native
stops and original misses retain their grades.
"""
import argparse
from collections import Counter
from copy import copy
import hashlib
import json
from pathlib import Path
import subprocess
import struct
from functools import partial

from filia_inventory import D, F, LP, MP, MK, mirror
from filia_reference import UnsupportedTransition, _Trial, _Viewport
from roster_fast import FastRosterReference
from roster_inventory import ROOT
from roster_reserve_tools import runner
from roster_team import Reserve
import roster_spawn_scene as objects
import roster_entities as entities
import roster_categories as categories
import team_native_handoff


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify_host_pins(path, host):
    seal = json.loads(path.read_bytes())
    base = path.resolve().parent
    if seal.get("schema") != 1 or not seal.get("files"):
        raise ValueError("Invalid Marie observer input seal")
    pinned_host = False
    for name, expected in seal["files"].items():
        target = (base / name).resolve()
        if not target.is_relative_to(base) or sha(target) != expected:
            raise ValueError("Changed Marie observer input: " + name)
        pinned_host |= target == host.resolve()
    if not pinned_host:
        raise ValueError("Host executable absent from Marie observer input seal")
    return seal


def keys(strength):
    result = [0] * 4 + [D, D | F, F | (LP << strength)]
    result += [0] * (90 - len(result))
    result += [MP | MK] + [0] * 349 + [MP | MK] + [0] * 349
    # A fresh direction-independent normal proves the returned point is
    # actionable without assuming its facing after the tag-in ride.
    result += [LP] + [0] * 452
    return result


class Owner(Reserve):
    def apply_frame(self, frame, *, variant=False):
        for spawn in frame["spawns"]:
            if self.tables.arguments[2] == "marie":
                self.objects.spawn(self, spawn)
            elif spawn["child"] not in self.tables.visual or any(e[4][0] not in (1, 32) for e in spawn["script"]):
                raise UnsupportedTransition(f"unmeasured team child {spawn['child']}")
        return _Trial.apply_frame(self, dict(frame, spawns=[]), variant=variant)


class BunnyObjects(objects._Objects):
    def spawn(self, carrier, spawn):
        body = super().spawn(carrier, spawn)
        if body is not None and self.name == "marie" and spawn["child"] == 33:
            # Child allocation 0049A260 -> 005A83F0 -> 00495F80 calls
            # 00491850(1). The general scene fixture clears this class byte,
            # disabling 00491B40 even for Bunny's static move categories.
            # Execute the constructor's class initialization before its
            # unrelated slot clearing; retain the legal spawn's live state.
            from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
            n = body.native
            n.put(n.stack, "II", n.stop, 1)
            n.cpu.reg_write(UC_X86_REG_ECX, body.actor)
            n.cpu.reg_write(UC_X86_REG_ESP, n.stack)
            n.run(0x491850, 0x491866)
            if bytes(n.cpu.mem_read(body.actor + 0x2d0, 1)) != b"\x01":
                raise RuntimeError("Original Bunny entity constructor class mismatch")
        return body


def measure(oracle, player, right, opponent, strength):
    oracle.marie_progress = dict(rows=[], handoffs=[], created=[])
    n = oracle.native
    n.set_floor(64)
    n.put(0xc5efe4, "I", 1)
    tables = [oracle.table(name) for name in ("marie", "filia", opponent)]
    for table in tables:
        table.supported = range(len(table.moves))
    ids = [{m["name"]: m["index"] for m in table.moves} for table in tables]
    x = 1200 if right else 2550
    enemy_x = x + (1300 if right else -1300)
    a = Owner(n, tables[0], right, x, 1300, 500)
    a.configure(0, False, ids[0]["Stand"], player)
    bn, en = copy(n), copy(n)
    bn.entity += 0x20000
    en.entity += 0x40000
    b = Owner(bn, tables[1], right, x, 1300, 500)
    b.configure(1, False, ids[1]["Offscreen_Idle_Loop"], player)
    enemy = Owner(en, tables[2], not right, enemy_x, 1300, 500)
    enemy.configure(0, False, ids[2]["Stand"], 3 - player)
    for actor in (a, b):
        n.put(actor.actor + 0x2d8, "I", enemy.actor)
        actor.set(0xf, 0)
        actor.set(0x10, 3750)
    n.put(enemy.actor + 0x2d8, "I", a.actor)
    b.point = a.actor
    view = _Viewport(a)
    a.viewport = b.viewport = enemy.viewport = view
    tagged = [v for v in (a, enemy) if v.tables.arguments[2] == "marie"]
    image, head, count = categories._registry({v.actor: v.tables.definitions for v in tagged})
    category_base = a.tables.allocate(len(image))
    relocated = bytearray(image)
    for offset, (word,) in enumerate(struct.iter_unpack("<I", image)):
        if categories.BASE <= word <= categories.BASE + len(image):
            struct.pack_into("<I", relocated, offset * 4, category_base + word - categories.BASE)
    n.cpu.mem_write(category_base, bytes(relocated))
    n.put(0xc60314, "II", category_base + head - categories.BASE, count)
    for actor in tagged:
        actor.dispatch = partial(categories._dispatch, actor)
    if not hasattr(oracle, "marie_bank"):
        n.cpu.mem_map(objects.BASE, entities.STRIDE * 2 * objects.LIMIT)
        oracle.marie_bank = {}
    pair = (a, enemy) if player == 1 else (enemy, a)
    a.objects = BunnyObjects(oracle.collision, pair, player - 1, oracle.marie_bank, {"seeded"})
    if opponent == "marie":
        enemy.objects = BunnyObjects(oracle.collision, pair, 2 - player, oracle.marie_bank, {"seeded"})
    masks = keys(strength)
    if not right:
        masks = list(map(mirror, masks))
    active, reserve, slot, order = a, b, 0, [0, 1, 2]
    rows, handoffs = [], []
    oracle.marie_progress.update(rows=rows, handoffs=handoffs, created=a.objects.created)
    for tick, mask in enumerate(masks):
        before = len(a.path)
        view.pair(active, enemy, tick == 0)
        # The original offscreen exit links read 0D from 0049BC5C.
        # Reuse the active-pair camera while testing the real reserve body.
        view.actor(view.rider, player - 1, reserve.x, reserve.y, reserve.right,
                   reserve.fighter["camera_bounds"])
        reserve.set(0x0d, view.edge(view.rider))
        reserve.set(0x1f, active.x)
        reserve.set(0x20, active.y + n.floor)
        reserve.advance(0)
        enemy.advance(0)
        active.advance(mask)
        if active.slot(0x93):
            handoff = team_native_handoff.regular_tag(reserve, active, enemy, player,
                                                       slot, 1 - slot, order=order)
            handoffs.append(dict(tick=tick, **handoff))
            order, slot = handoff["order"], 1 - slot
            active, reserve = reserve, active
        a.objects.advance()
        a.objects.contacts()
        if opponent == "marie":
            enemy.objects.advance()
        rows.append(dict(tick=tick, active=slot, move=a.current,
                         selections=a.path[before:], point=a.slot(0x1b),
                         meter=a.slot(0x42), x=a.x, y=a.y,
                         partner_move=b.current, partner_point=b.slot(0x1b),
                         enemy_move=enemy.current, enemy_life=enemy.slot(0x40),
                         children=[dict(child=v.child, move=v.current,
                             record=int(v.native.get(v.actor-v.native.entity+0x3a4,"i")[0]),
                             ticks_left=int(v.native.get(v.actor-v.native.entity+0x3a8,"i")[0])-1,
                             pose=v.pose, x=v.x, y=v.y, vx=v.slot(0x9e), vy=v.slot(0x9f))
                             for v in a.objects.live]))
    return dict(id=f"marie.vs-{opponent}.p{player}.bunny-tag-{strength}.{'r' if right else 'l'}",
                player=player, right=right, opponent=opponent, strength=strength,
                keys=masks, rows=rows, handoffs=handoffs, created=a.objects.created)


def positive(row):
    frames, handoffs = row["rows"], row["handoffs"]
    return (len(frames) == len(keys(row["strength"]))
            and [f["tick"] for f in frames] == list(range(len(frames)))
            and [(h["old_slot"], h["new_slot"], h["tick"]) for h in handoffs] == [(0, 1, 90), (1, 0, 440)]
            and row["created"].count(33) == 1
            and any(any(c["child"] == 33 for c in f["children"]) for f in frames[20:90])
            and any(any(c["child"] == 33 for c in f["children"]) for f in frames[90:440])
            and frames[-1]["active"] == 0 and frames[-1]["point"] == 1
            and any(f["move"] in (112, 113) for f in frames[790:])
            and frames[-1]["move"] == 21 and not frames[-1]["children"])


def matrix():
    return [(p, r, o, s) for p in (1, 2) for r in (False, True)
            for o in ("marie", "filia") for s in range(3)]


def validate(report, sources, *, full=True):
    if report["sources"] != sources:
        raise ValueError("Changed original executable, assets or scoped native fixture")
    actual = [(r["player"], r["right"], r["opponent"], r["strength"]) for r in report["results"]]
    if actual != matrix()[:len(actual)] or full and actual != matrix():
        raise ValueError("Incomplete, duplicate or reordered Marie assignment matrix")
    if report["cases"] != len(actual) or report["full_panel"] != (actual == matrix()):
        raise ValueError("Inconsistent Marie native counts")
    if report["counts"] != Counter(r["status"] for r in report["results"]):
        raise ValueError("Changed native grades")
    if report["ticks"] != sum(len(r["rows"]) for r in report["results"]):
        raise ValueError("Changed native timeline lengths")
    for r in report["results"]:
        if r["status"] not in ("confirmed", "unreached", "unsupported", "error"):
            raise ValueError("Unknown original grade")
        wanted = keys(r["strength"])
        if not r["right"]:
            wanted = list(map(mirror, wanted))
        if r.get("keys", wanted) != wanted or r["status"] == "confirmed" and "keys" not in r:
            raise ValueError("Changed physical input masks " + r["id"])
        if [f["tick"] for f in r["rows"]] != list(range(len(r["rows"]))):
            raise ValueError("Noncontiguous original timeline")
        if r["status"] == "confirmed" and (not r["confirmed"] or not positive(r)):
            raise ValueError("Unconfirmed original summon/tag/recovery outcome")
    return report["results"]


def read_host(text, wanted):
    output, current = {}, None
    for line in text.splitlines():
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "MARIE_BEGIN":
            if current is not None or len(parts) != 5 or parts[1] in output:
                raise ValueError("Duplicate or nested host timeline")
            current = parts[1]
            output[current] = dict(length=int(parts[2]), restore=int(parts[3]),
                                   rollback_differences=int(parts[4]), rows=[])
        elif parts[0] == "MARIE_END":
            if current != parts[1] or len(parts) != 2:
                raise ValueError("Mismatched host end marker")
            current = None
        elif current:
            count = int(parts[11])
            if len(parts) != 13 + 9 * count:
                raise ValueError("Malformed complete host child observation")
            values = list(map(float, parts[:12]))
            children = [list(map(float, parts[12+i*9:21+i*9])) for i in range(count)]
            row = dict(zip(("tick", "active", "tag", "departing", "cooldown", "entry",
                            "meter", "move", "x", "y", "enemy_life", "count"), values))
            row.update(children=children, checksum=int(parts[-1]))
            if row["tick"] != len(output[current]["rows"]):
                raise ValueError("Noncontiguous host timeline")
            output[current]["rows"].append(row)
        else:
            raise ValueError("Unrecognized host output")
    if current is not None or set(output) != set(wanted):
        raise ValueError("Missing or extra host timelines")
    for name, row in output.items():
        if row["length"] != len(wanted[name]["keys"]) or len(row["rows"]) != row["length"] or row["restore"] != 80:
            raise ValueError("Truncated host/restoration timeline")
    return output


def comparison(native, host):
    rows = host["rows"]
    final = rows[-1]
    positive_host = (any(r["count"] for r in rows[:90])
        and any(r["active"] == 1 and r["count"] for r in rows[90:440])
        and any(r["active"] == 1 and not (r["tag"] or r["departing"] or r["entry"]) for r in rows[90:440])
        and any(r["move"] in (112, 113) for r in rows[790:])
        and final["active"] == 0 and final["move"] == 21 and not final["count"]
        and not (final["tag"] or final["departing"] or final["entry"] or final["cooldown"]))
    differences, cosmetic = [], []
    observed = 0
    for original, actual in zip(native["rows"], rows):
        expected = [v for v in original["children"] if v["child"] == 33]
        got = actual["children"]
        if len(expected) != len(got):
            differences.append(dict(tick=original["tick"], field="bunny_count", original=len(expected), host=len(got)))
            continue
        for a, b in zip(expected, got):
            observed += 1
            # Input/animation choice remains explicit presentation evidence.
            if [a["move"], a["record"], a["ticks_left"], a["pose"]] != b[1:5]:
                cosmetic.append(dict(tick=original["tick"], original=[a[k] for k in ("move","record","ticks_left","pose")], host=b[1:5]))
            for field, value in zip(("x", "y", "vx", "vy"), b[5:]):
                if struct.pack("<f", a[field]) != struct.pack("<f", value):
                    differences.append(dict(tick=original["tick"], field=field, original=a[field], host=value))
    return dict(id=native["id"], status=(native["status"] if native["status"] != "confirmed" else
                "different" if differences or cosmetic or not positive_host or host["rollback_differences"] else "matched"),
                native_positive=native["status"] == "confirmed", host_positive=positive_host,
                ordinary_ticks=len(rows), restored_ticks=len(rows)-80,
                rollback_differences=host["rollback_differences"], child_observations=observed,
                physics_differences=len(differences), first_physics=differences[:4],
                animation_differences=len(cosmetic), first_animation=cosmetic[:4])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=ROOT / "build/roster-c61")
    cli.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--limit", type=int)
    cli.add_argument("--reference", type=Path)
    cli.add_argument("--host", type=Path)
    cli.add_argument("--host-pins", type=Path)
    args = cli.parse_args()
    args.fast = True
    args.out.mkdir(parents=True, exist_ok=True)
    dump = args.build / "skullgirls-foit-dump.exe"
    paths = [Path(__file__), Path(team_native_handoff.__file__), Path(objects.__file__), Path(categories.__file__),
             Path(entities.__file__), ROOT / "scripts/roster_team.py", ROOT / "scripts/filia_team.py",
             ROOT / "scripts/filia_reference.py", ROOT / "scripts/roster_reference.py", ROOT / "scripts/roster_fast.py"]
    sources = {**runner.dependencies(args, dump), **{p.name: sha(p) for p in paths}}
    oracle = None if args.reference else FastRosterReference(args.exe, dump, args.data, args.modules)
    rows = []
    if args.reference:
        report = json.loads(args.reference.read_bytes())
        rows = validate(report, sources, full=not args.limit)
    for p, r, o, s in ([] if args.reference else matrix()[:args.limit or len(matrix())]):
        try:
            row = measure(oracle, p, r, o, s)
            row["confirmed"] = positive(row)
            row["status"] = "confirmed" if row["confirmed"] else "unreached"
        except Exception as exc:
            row = dict(id=f"marie.vs-{o}.p{p}.bunny-tag-{s}.{'r' if r else 'l'}",
                       player=p, right=r, opponent=o, strength=s,
                       **oracle.marie_progress, confirmed=False,
                       status="unsupported" if isinstance(exc, UnsupportedTransition) else "error",
                       reason=type(exc).__name__ + ": " + str(exc))
        rows.append(row)
        print(row["id"], row["status"], row.get("reason", ""), flush=True)
    report = dict(sources=sources, cases=len(rows), full_panel=len(rows)==24,
                  counts=Counter(r["status"] for r in rows), ticks=sum(len(r["rows"]) for r in rows), results=rows)
    validate(report, sources, full=not args.limit)
    if sources != {**runner.dependencies(args, dump), **{p.name: sha(p) for p in paths}}:
        raise RuntimeError("Original fixture inputs changed during Marie measurement")
    (args.out / "original.json").write_bytes(runner.encode(report))
    if args.host:
        if args.host_pins:
            verify_host_pins(args.host_pins, args.host)
        requests = []
        for r in rows:
            masks = keys(r["strength"])
            if not r["right"]:
                masks = list(map(mirror, masks))
            requests.append(" ".join(map(str, [r["id"], r["player"], int(r["right"]), r["opponent"],len(masks),80,*masks])))
        run = subprocess.run([args.host,args.data],input="\n".join(requests)+"\n",capture_output=True,text=True)
        if args.host_pins:
            verify_host_pins(args.host_pins, args.host)
        (args.out / "host.log").write_text(run.stdout+run.stderr,encoding="utf-8")
        controls = {r["id"]: dict(keys=keys(r["strength"])) for r in rows}
        host = read_host(run.stdout, controls)
        results = [comparison(r,host[r["id"]]) for r in rows]
        compared = dict(scope="original regular-tag roles and complete Dust Bunny count, animation and physics; complete host input/restoration timelines",
                        host_sha256=sha(args.host), host_log_sha256=sha(args.out/"host.log"),
                        original_sha256=sha(args.out/"original.json"), cases=len(results),
                        counts=Counter(r["status"] for r in results), results=results,
                        native_stage_contact_limit="Incoming point tag attacks are not paired collision trials in this resource fixture.",
                        presentation_limit="Child move, record, ticks and pose are strict. Rendered pixels, palettes and audio remain outside this observer.")
        if args.host_pins:compared["host_pins_sha256"] = sha(args.host_pins)
        (args.out/"comparison.json").write_bytes(runner.encode(compared))
        print(compared["counts"],flush=True)
        return int(run.returncode != 0 or any(r["status"] != "matched" for r in results))
    return int(any(r["status"] != "confirmed" for r in rows))


if __name__ == "__main__":
    raise SystemExit(main())
