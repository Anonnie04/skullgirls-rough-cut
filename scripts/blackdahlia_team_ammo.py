"""Measure Dahlia's legal shots and regular-tag resource continuity in x86.

The native controls retain actor objects through the original stage handoff.
Projectile births are recorded but excluded from this owner-resource probe;
it does not establish projectile collisions or a full match timeline.
"""
import argparse
from copy import copy
import hashlib
import json
from pathlib import Path
import subprocess

from filia_inventory import D, F, LP, MP, MK, mirror
from filia_reference import _Trial, _Viewport
from roster_fast import FastRosterReference
from roster_inventory import ROOT
from roster_team import Reserve
from roster_reserve_tools import runner
import team_native_handoff


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


class Owner(Reserve):
    def apply_frame(self, frame, *, variant=False):
        self.omitted.extend(spawn["child"] for spawn in frame["spawns"])
        if any(spawn["child"] == 54 for spawn in frame["spawns"]):
            raise ValueError("A reload manager is outside the shot/tag owner control")
        return _Trial.apply_frame(self, dict(frame, spawns=[]), variant=variant)


def measure(oracle, player, right, shots):
    n = oracle.native
    n.put(0xC5EFE4, "I", 1)
    dahlia, filia = oracle.table("blackdahlia"), oracle.table("filia")
    for table in (dahlia, filia):
        table.supported = range(len(table.moves))
    ids = [{m["name"]: m["index"] for m in table.moves} for table in (dahlia, filia)]
    x = 1200 if right else 2550
    enemy_x = x + (1300 if right else -1300)
    a = Owner(n, dahlia, right, x, 1300, 500)
    a.configure(0, False, ids[0]["Stand"], player)
    other, enemy_native = copy(n), copy(n)
    other.entity += 0x20000
    enemy_native.entity += 0x40000
    b = Owner(other, filia, right, x, 1300, 500)
    b.configure(1, False, ids[1]["Offscreen_Idle_Loop"], player)
    enemy = Owner(enemy_native, filia, not right, enemy_x, 1300, 500)
    enemy.configure(0, False, ids[1]["Stand"], 3-player)
    for actor in (a, b):
        n.put(actor.actor + 0x2d8, "I", enemy.actor)
        actor.set(0xf, 0)
        actor.set(0x10, 3750)
    n.put(enemy.actor + 0x2d8, "I", a.actor)
    b.point = a.actor
    view = _Viewport(a)
    a.viewport = b.viewport = view
    for actor in (a, b, enemy):
        actor.omitted = []
    keys = [0] * 4
    for _ in range(shots):
        keys += [D, D | F, F | LP] + [0] * 100
    keys += [MP | MK] + [0] * 249 + [MP | MK] + [0] * 280
    if not right:
        keys = list(map(mirror, keys))
    active, reserve, slot, order = a, b, 0, [0, 1, 2]
    rows, handoffs = [], []
    for tick, key in enumerate(keys):
        view.pair(active, enemy, tick == 0)
        reserve.set(0x1f, active.x)
        reserve.set(0x20, active.y + n.floor)
        reserve.advance(0)
        enemy.advance(0)
        active.advance(key)
        if active.slot(0x93):
            before = a.slot(0x63)
            result = team_native_handoff.regular_tag(reserve, active, enemy, player,
                                                      slot, 1-slot, order=order)
            if before != a.slot(0x63):
                raise ValueError("The original stage handoff changed Dahlia ammunition")
            handoffs.append(dict(tick=tick, ammunition=before, **result))
            order, slot = result["order"], 1-slot
            active, reserve = reserve, active
        rows.append(dict(tick=tick, active=slot, move=a.current, ammunition=a.slot(0x63),
                         point=a.slot(0x1b), reserve_number=a.slot(0x1a)))
    spent = 6111111 - shots * 1000000
    if ([(h["old_slot"], h["new_slot"]) for h in handoffs] != [(0, 1), (1, 0)]
            or any(row["ammunition"] != spent for row in rows if row["active"] == 1)
            or handoffs[0]["ammunition"] != spent or handoffs[1]["ammunition"] != spent
            or rows[-1]["ammunition"] != spent - 1000000 or a.current != ids[0]["Stand"]):
        raise ValueError("Unconfirmed original ammunition/tag round trip")
    return dict(id=f"blackdahlia.p{player}.shots-{shots}.{'r' if right else 'l'}", player=player,
                right=right, shots=shots, keys=keys, handoffs=handoffs, rows=rows,
                omitted_projectiles=sorted(set(a.omitted + b.omitted + enemy.omitted)),
                bench_ammunition=spent, returned_ammunition=rows[-1]["ammunition"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, default=ROOT / "build/roster-w57")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--host", type=Path, help="Also run the independent 24-case legal host team suite")
    args = parser.parse_args()
    dump = args.build / "skullgirls-foit-dump.exe"
    paths = [Path(__file__), Path(team_native_handoff.__file__), ROOT / "scripts/roster_team.py",
             ROOT / "scripts/filia_team.py", ROOT / "scripts/filia_reference.py",
             ROOT / "scripts/roster_reference.py", ROOT / "scripts/roster_fast.py"]
    args.fast = True
    def dependencies():
        # Keep the standard native-code, asset, interpreter and Unicorn pins,
        # then add these scoped team helpers without changing solo cache keys.
        return {**runner.dependencies(args, dump), **{path.name: sha(path) for path in paths}}
    sources = dependencies()
    args.out.mkdir(parents=True, exist_ok=True)
    oracle = FastRosterReference(args.exe, dump, args.data, args.modules)
    oracle.native.set_floor(64)
    results = []
    for player in (1, 2):
        for right in (False, True):
            for shots in (1, 3):
                result = measure(oracle, player, right, shots)
                results.append(result)
                print(result["id"], result["bench_ammunition"], result["returned_ammunition"], flush=True)
    if sources != dependencies():
        raise ValueError("Original fixture changed during measurement")
    report = dict(scope="Original owner ammunition and regular tag phase controls", sources=sources,
                  cases=len(results), handoffs=sum(len(r["handoffs"]) for r in results),
                  ticks=sum(len(r["rows"]) for r in results), results=results)
    output = args.out / "report.json"
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if args.host:
        host_hash = sha(args.host)
        run = subprocess.run([args.host, args.data, "--ammo-team"], text=True, capture_output=True)
        (args.out / "host.log").write_text(run.stdout + run.stderr, encoding="utf-8")
        report["host"] = dict(sha256=host_hash, exit_code=run.returncode,
                              scope="24 legal tag/assist/DHC team round trips with restored host playback",
                              log_sha256=sha(args.out / "host.log"))
        observed = [tuple(map(int, line.split()[1:5])) for line in run.stdout.splitlines()
                    if line.startswith("AMMO_TEAM ")]
        expected = {(side, int(right), shots, route) for side in (0, 1) for right in (False, True)
                    for shots in (1, 3) for route in (0, 1, 2)}
        report["host"]["complete_matrix"] = len(observed) == len(expected) and set(observed) == expected
        output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
        if run.returncode or sha(args.host) != host_hash or not report["host"]["complete_matrix"]:
            raise ValueError("Host team suite failed or changed; see host.log")
    print(report["cases"], "native owner controls,", report["handoffs"], "original stage handoffs,",
          report["ticks"], "ticks")


if __name__ == "__main__":
    main()
