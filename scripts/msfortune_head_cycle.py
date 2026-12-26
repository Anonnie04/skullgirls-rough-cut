"""Compare legally detached heads through held and cancelled Cat Call."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
import zlib

from filia_inventory import B, D, LP, mirror
import roster_native
from roster_command_meter import stage_meter

runner = roster_native.runner
ROOT = runner.ROOT
FIELDS = ("tick", "active_slot", "owner_move", "headless", "signal", "heads", "head_move",
          "head_pose", "head_x", "head_y", "head_right", "head_scale", "head_opacity", "meter", "life", "p2_life")


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def cases():
    for when in (180, 260):
        for held in (2, 150):
            keys = [0]*4 + [D, D|B, B|LP] + [0]*(when-7) + [D, D|B, B|LP] + [LP]*(held-1) + [0]*220
            for opponent in ("msfortune", "filia"):
                for player in (1, 2):
                    for right in (True, False):
                        active = keys if right else list(map(mirror, keys))
                        frames = [[key, 0] if player == 1 else [0, key] for key in active]
                        x = 1200 if right else 2550
                        yield dict(id=f"msfortune.vs-{opponent}.p{player}.head-recall-{when}-hold{held}.{'r' if right else 'l'}",
                                   character="msfortune", opponent=opponent, player=player, right=right,
                                   facing_right=right if player == 1 else not right,
                                   x=x if player == 1 else x+(1300 if right else -1300),
                                   gap=1300, meter=[500, 500], source=21, primary_target=160, expected_move=160,
                                   requires="", category="head-cycle", intent="move", recall_tick=when+2,
                                   hold=held, frames=frames)


def original(oracle, case):
    scene = oracle.collision
    extra = scene.extra_fields
    witness = []

    def observe(first, second):
        point = (first, second)[case["player"]-1]
        head = [child for child in point.spawn_objects.live if child.child == 0 and not child.dead]
        check(len(head) == 1, "Original Fortune must have one persistent head")
        head = head[0]
        witness.append(dict(tick=len(witness), active_slot=0, owner_move=point.current,
                            headless=point.slot(0x8b), signal=point.slot(0xb0), heads=1,
                            head_move=head.current, head_pose=head.pose, head_x=head.x, head_y=head.y,
                            head_right=int(head.right), head_scale=head.slot(0xa4), head_opacity=head.slot(0xa6),
                            meter=stage_meter(point.native, point.actor, observe=True),
                            life=first.slot(0x40), p2_life=second.slot(0x40)))
        return extra(first, second)

    scene.extra_fields = observe
    try:
        frames = list(oracle.run_case(case))
    finally:
        scene.extra_fields = extra
    check(len(frames) == len(witness) == len(case["frames"]), "Incomplete original head cycle")
    return dict(frames=frames, witness=witness)


def outcome(case, rows):
    tick = case["recall_tick"]
    if (len(rows) != len(case["frames"]) or any(row["heads"] != 1 for row in rows)
            or not any(row["owner_move"] == 164 and row["headless"] == 1 for row in rows[:tick])
            or not any(row["owner_move"] in (160, 161) for row in rows[tick:tick+8])):
        return "The legal detach and recall commands did not reach their original states"
    if case["hold"] == 150:
        if rows[-1]["headless"] != 0 or rows[-1]["head_move"] != 0:
            return "The original held Cat Call did not reattach its head"
    elif rows[-1]["headless"] != 1 or not any(row["owner_move"] == 162 for row in rows[tick:]):
        return "The original short Cat Call did not cancel while remaining headless"


def host(binary, data, trials, restore):
    requests = []
    for case in trials:
        values = [case["id"], case["opponent"], case["player"]-1, int(case["right"]), 0, len(case["frames"])]
        values.extend(value for frame in case["frames"] for value in frame)
        requests.append(" ".join(map(str, values)))
    mode = "--head-trace-restore" if restore else "--head-trace"
    result = subprocess.run([binary, data, mode], input="\n".join(requests)+"\n", text=True,
                            capture_output=True, timeout=600, check=True)
    output = {case["id"]: [] for case in trials}
    for line in result.stdout.splitlines():
        ident, *fields = line.split()
        check(ident in output and len(fields) == len(FIELDS)+1, "Unexpected Fortune head output")
        row = dict(zip(FIELDS, map(float, fields[:-1]), strict=True), checksum=int(fields[-1]))
        check(row["tick"] == len(output[ident]), "Noncontiguous Fortune head output")
        output[ident].append(row)
    check(all(len(output[case["id"]]) == len(case["frames"]) for case in trials), "Incomplete host head cycle")
    return output


def difference(native, actual):
    check(len(native) == len(actual), "Head cycle length changed")
    for tick, (first, second) in enumerate(zip(native, actual, strict=True)):
        fields = {key: [first[key], second[key]] for key in FIELDS if not runner.filia.equal(first[key], second[key])}
        if fields:
            return dict(tick=tick, differences=fields)


def packed(path):
    return json.loads(zlib.decompress(path.read_bytes()))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    runner.save(path, zlib.compress(runner.encode(value)))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=ROOT / "build/roster-w57")
    cli.add_argument("--host", type=Path)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--cache", type=Path, required=True)
    cli.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    cli.add_argument("--native-only", action="store_true")
    cli.add_argument("--cached", action="store_true")
    cli.add_argument("--verify-only", action="store_true")
    args = cli.parse_args()
    args.fast = True
    roster_native.install()
    trials = list(cases())
    runner.validate(trials)
    dump = args.build / "skullgirls-foit-dump.exe"
    sources = runner.dependencies(args, dump, "msfortune")
    for path in (Path(__file__), Path(stage_meter.__code__.co_filename)):
        sources[path.name] = runner.filia.digest(path)
    key = runner.key(sources)
    args.out.mkdir(parents=True, exist_ok=True)
    encoded = b"".join(runner.encode(case)+b"\n" for case in trials)
    input_path = args.out / "inputs.jsonl"
    if args.verify_only:
        check(input_path.read_bytes() == encoded, "Changed head-cycle inputs")
    else:
        runner.save(input_path, encoded)
    oracle = None
    originals = {}
    for case in trials:
        path = args.cache / key / (runner.key(case)+".z")
        if path.is_file():
            native = packed(path)
        else:
            check(not args.cached and not args.verify_only, "Missing original head cycle")
            if oracle is None:
                runner.init_oracle(args.exe, dump, args.data, args.modules, True)
                oracle = runner.oracle
            native = original(oracle, case)
            save(path, native)
        originals[case["id"]] = (native, path)
    actual = restored = None
    binary = args.host or args.build / "msfortune-moves-test.exe"
    simulator = None if args.native_only else runner.filia.digest(binary)
    if not args.native_only:
        if args.verify_only:
            actual, restored = (packed(args.out / (label+".z")) for label in ("normal", "restored"))
        else:
            actual, restored = (host(binary, args.data, trials, value) for value in (False, True))
            save(args.out / "normal.z", actual);save(args.out / "restored.z", restored)
    results = []
    for case in trials:
        native, path = originals[case["id"]]
        missed = outcome(case, native["witness"])
        first = difference(native["witness"], actual[case["id"]]) if actual else None
        rollback = actual[case["id"]] != restored[case["id"]] if actual else False
        results.append(dict(id=case["id"], status="different" if first or rollback else "unreached" if missed else
                            "measured" if args.native_only else "matched", outcome_error=missed, first=first,
                            rollback=rollback, checked=len(native["witness"]),
                            reference_file=path.as_posix(), reference_sha256=runner.filia.digest(path)))
    report = dict(character="msfortune", simulator_sha256=simulator, reference_hashes=sources,
                  reference_key=key, inputs_sha256=runner.key(trials), cases=len(trials),
                  checked=sum(row["checked"] for row in results), counts=Counter(row["status"] for row in results),
                  rollback_differences=sum(row["rollback"] for row in results), results=results)
    if args.verify_only:
        check(json.loads((args.out / "report.json").read_bytes()) == report, "Changed head-cycle report")
    else:
        runner.save(args.out / "report.json", runner.encode(report))
    print(report["counts"], report["checked"], "ticks", flush=True)
    for row in results:
        if row["first"] or row["outcome_error"]:
            print(row["id"], row["first"], row["outcome_error"], flush=True)
    return int(any(row["status"] not in ("matched", "measured") for row in results))


if __name__ == "__main__":
    raise SystemExit(main())
