"""Verify held-intro banks and serialized host rows for the first-pass inventory."""

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys
import zlib

from roster_intro_choices import BUTTONS, CHARACTERS, FIELDS, ROOT, result, runner
from roster_intro_merge import check, read


def replay(folder, name, cases, restored):
    label = "restore" if restored else "normal"
    lines = (folder / (label + ".in")).read_text("ascii").splitlines()
    expected = [name]
    for key, case in cases.items():
        fields = (key, case["side"], case["facing"], case["held"], case["seed"],
                  len(case["rows"]), 6 if restored else -1)
        expected.append(" ".join(map(str, fields)))
    check(lines == expected, "Wrong host inputs in " + name)
    output = {key: [] for key in cases}
    for line in (folder / (label + ".txt")).read_text("ascii").splitlines():
        key, tick, *payload = line.split()
        row = list(map(float, payload))
        check(key in output and int(tick) == len(output[key]) and len(row) == len(FIELDS)
              and all(map(math.isfinite, row)), "Malformed host output " + key)
        output[key].append(row)
    check(all(len(output[k]) == len(cases[k]["rows"]) for k in cases), "Missing host row in " + name)
    return output


def verify(name, folder, host, sources, seed):
    report = read(folder / "report.json")
    check(report["character"] == name and report["sources"] == sources and report["host"] == host,
          "Stale report for " + name)
    path = folder / (runner.key([name, seed, sources]) + ".z")
    bank = json.loads(zlib.decompress(path.read_bytes()))
    cases = bank["cases"]
    check(bank["sources"] == sources and bank["character"] == name
          and bank["key"] == report["original"] == runner.key(cases), "Stale original for " + name)
    controls = {
        f"{name}.p{side + 1}.{button}.{'r' if facing else 'l'}": (side, facing, 16 << index, seed)
        for side in (0, 1) for facing in (1, 0) for index, button in enumerate(BUTTONS)
    }
    check(list(cases) == list(controls), "Unpaired input set for " + name)
    for key, case in cases.items():
        actual = tuple(case[k] for k in ("side", "facing", "held", "seed"))
        rows = case["rows"]
        check(actual == controls[key] and not case["reason"] and len(rows) == (41 if actual[0] else 11)
              and all(len(row) == len(FIELDS) and row[-1] == 1 and all(map(math.isfinite, row))
                      for row in rows[:-1])
              and len(rows[-1]) == len(FIELDS) and rows[-1][-1] == 2 and all(map(math.isfinite, rows[-1])),
              "Invalid controller handoff in " + key)
    normal = replay(folder, name, cases, False)
    restored = replay(folder, name, cases, True)
    results = [result(k, c, normal[k], restored[k]) for k, c in cases.items()]
    check(results == report["results"], "Changed comparisons in " + name)
    counts = Counter(r["status"] for r in results)
    matched = counts["matched"] == len(results)
    return dict(status="reported" if matched else "partial", checked=len(results), counts=counts,
                frames=sum(r["checked"] for r in results), rollback_differences=sum(r["rollback"] for r in results),
                original_commands=sum(r["original_command_seen"] for r in results),
                evidence=(folder / "report.json").as_posix(), original=bank["key"], host=host,
                gaps=[] if matched else ["See held-button differences through the first entrance cue."])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "reports", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = parser.parse_args()
    args.fast = True
    args.dump = args.dump or args.build / ("skullgirls-foit-dump" + runner.EXT)
    host = runner.filia.digest(args.build / ("intro-moves-test" + runner.EXT))
    sources = runner.dependencies(args, args.dump)
    for name in ("roster_intro_points", "roster_intro_native", "roster_anchors", "roster_intros",
                 "roster_entities", "roster_umbrella_intro", "roster_hunger", "roster_intro_choices"):
        path = ROOT / "scripts" / (name + ".py")
        sources[path.name] = runner.filia.digest(path)
    check(args.reports.resolve() not in args.out.resolve().parents, "Keep the original reports intact")
    trial = {}
    counts = Counter()
    for name in CHARACTERS:
        item = verify(name, args.reports / name, host, sources, args.seed)
        trial[name] = item
        counts.update(item["counts"])
    frames = sum(item["frames"] for item in trial.values())
    summary = dict(host=host, frames=frames, counts=counts,
                   characters={name: item["counts"] for name, item in trial.items()})
    check(summary == read(args.reports / "report.json"), "Changed aggregate")
    summary["characters"] = {name: {"intro-choice": item} for name, item in trial.items()}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(runner.encode(summary))
    print(dict(counts), frames)
    return int(counts["matched"] != 408)


if __name__ == "__main__":
    sys.exit(main())

