"""Compare every held Peacock entrance button combination with the original selector."""

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import zlib

from roster_intro_choices import FastRosterReference, FIELDS, ROOT, native, route, run, result, runner
from roster_intro_choice_report import replay
from roster_intro_merge import check


GROUPS = (3, 5, 6, 7, 24, 40, 48, 56)


def category(buttons):
    if buttons & (buttons - 1) == 0:
        return "single"
    return "group" if buttons in GROUPS else "mixed"


def controls(seed):
    return {
        f"peacock.p{side + 1}.{buttons}.{'r' if facing else 'l'}":
        (side, facing, buttons << 4, seed)
        for side in (0, 1) for facing in (1, 0) for buttons in range(1, 64)
    }


def validate(bank, sources, seed):
    cases = bank["cases"]
    check(bank["character"] == "peacock" and bank["sources"] == sources
          and bank["key"] == runner.key(cases), "Stale original button bank")
    expected = controls(seed)
    check(list(cases) == list(expected), "Missing, duplicate or reordered button combinations")
    for key, case in cases.items():
        check(tuple(case[k] for k in ("side", "facing", "held", "seed")) == expected[key], key)
        rows = case["rows"]
        check(not case["reason"] and len(rows) == (41 if case["side"] else 11)
              and all(len(row) == len(FIELDS) and row[-1] == 1 for row in rows[:-1])
              and len(rows[-1]) == len(FIELDS) and rows[-1][-1] == 2, "Incomplete handoff " + key)
        choices = list(dict.fromkeys(move for _, move, _ in case["markers"] if move in bank["commands"]))
        check(choices == [case["command"]], "Unobserved or ambiguous original command " + key)
        if (case["held"] >> 4) in GROUPS:
            check(case["command"] == bank["car"], "Original group did not select Car " + key)
    return cases


def measure(args, sources):
    oracle = FastRosterReference(args.exe, args.dump, args.data, args.modules)
    scene = native.Entrance(oracle, "peacock")
    dispatcher, = [move for move in scene.table.moves if move["name"] == "IntroPose_Choice"]
    commands = sorted({link["target"] for link in dispatcher["transitions"]
                       if not link.get("state_only", False)})
    car, = {link["target"] for link in dispatcher["transitions"]
            if any(link["condition"]["steps"][0]["buttons"][group] == 3 for group in (8, 9))}
    cases = {}
    for key, (side, facing, held, seed) in controls(args.seed).items():
        markers = []
        rows = list(route(scene, side, facing, held, seed, markers))
        selected = list(dict.fromkeys(move for _, move, _ in markers if move in commands))
        check(len(selected) == 1, "Ambiguous original choice " + key)
        cases[key] = dict(side=side, facing=facing, held=held, seed=seed, command=selected[0],
                          rows=rows, reason=None, markers=markers)
        if len(cases) % 63 == 0:
            print(len(cases), "original button choices measured", flush=True)
    bank = dict(character="peacock", sources=sources, commands=commands, car=car,
                cases=cases, key=runner.key(cases))
    validate(bank, sources, args.seed)
    return bank


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--reference", type=Path, help="Existing original cases.z; leave its directory intact")
    parser.add_argument("--measure-only", action="store_true")
    parser.add_argument("--verify-only", action="store_true", help="Validate saved inputs, traces and report")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    args.fast = True
    args.host = args.build / ("intro-moves-test" + runner.EXT)
    args.dump = args.dump or args.build / ("skullgirls-foit-dump" + runner.EXT)
    check(0 <= args.seed <= 0xFFFFFFFF and not (args.measure_only and args.verify_only), "Invalid options")
    sources = runner.dependencies(args, args.dump)
    for name in ("roster_intro_choices", "roster_intro_native", "roster_anchors", "roster_intros",
                 "roster_intro_points", "roster_entities", "roster_umbrella_intro", "roster_hunger",
                 "peacock_intro_buttons"):
        path = ROOT / "scripts" / (name + ".py")
        sources[path.name] = runner.filia.digest(path)
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / "cases.z"
    if args.reference:
        check(not args.verify_only and args.reference.resolve() != path.resolve(), "Keep the reference intact")
        path.write_bytes(args.reference.read_bytes())
    if path.is_file():
        bank = json.loads(zlib.decompress(path.read_bytes()))
    else:
        check(not args.verify_only, "Missing original bank")
        bank = measure(args, sources)
        path.write_bytes(zlib.compress(json.dumps(bank, allow_nan=False).encode()))
    cases = validate(bank, sources, args.seed)
    if args.measure_only:
        return 0
    digest = runner.filia.digest(args.host)
    if args.verify_only:
        normal = replay(args.out, "peacock", cases, False)
        restored = replay(args.out, "peacock", cases, True)
    else:
        normal = run(args, "peacock", cases, args.out, False)
        restored = run(args, "peacock", cases, args.out, True)
    tests = [dict(result(key, case, normal[key], restored[key]),
                  category=category(case["held"] >> 4)) for key, case in cases.items()]
    counts = Counter(row["status"] for row in tests)
    groups = {name: dict(checked=sum(row["category"] == name for row in tests),
                        counts=Counter(row["status"] for row in tests if row["category"] == name))
              for name in ("single", "group", "mixed")}
    report = dict(character="peacock", host=digest, sources=sources, original=bank["key"],
                  results=tests, counts=counts, checked=len(tests), categories=groups,
                  frames=sum(row["checked"] for row in tests),
                  original_commands=sum(row["original_command_seen"] for row in tests),
                  rollback_differences=sum(row["rollback"] for row in tests))
    check(runner.filia.digest(args.host) == digest, "Host changed during replay")
    if args.verify_only:
        check(json.loads((args.out / "report.json").read_bytes()) == report, "Changed comparison report")
    else:
        (args.out / "report.json").write_bytes(runner.encode(report))
    print(dict(counts), report["frames"], groups, flush=True)
    return int(counts["matched"] != 252)


if __name__ == "__main__":
    sys.exit(main())
