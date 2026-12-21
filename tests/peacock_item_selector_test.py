"""Observe Peacock ItemDropShadow input links and compare original and host child records."""
from collections import Counter
from pathlib import Path
from unittest.mock import patch
import argparse
from hashlib import sha256
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import peacock_projectiles as shots
from roster_first_pass import save_json


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


def observe(oracle, case):
    """Log the predicate actually accepted by the installed child before its next marker."""
    expected, selected = [], []
    matches = shots.Shot.matches

    def record(child, condition, **options):
        accepted = matches(child, condition, **options)
        if accepted and child.child == 32:
            for index, link in enumerate(child.move["transitions"]):
                if condition is link["condition"]:
                    selected.append([len(expected), child.current, index, link["target"]])
        return accepted

    with patch.object(shots.Shot, "matches", record):
        for frame in oracle.trial(case):
            expected.append(frame)
    return expected, selected


def check(oracle, case, trace, rollback):
    expected, choices = observe(oracle, case)
    result = shots.diagnostics(case, trace, rollback)
    shots.compare(case, expected, trace, result)
    require(result["status"] == "matched", result)
    _, strength, hold = case.label.split("-")
    trigger = max(32, 8 + int(hold))
    require(choices == [[trigger, 1, 5 + int(strength), 2], [trigger + 1, 2, 4, 3]], case.name)
    require(rollback == len(expected) - 20 and len(expected) == len(case.frames), case.name)
    for t, move in ((trigger - 1, 1), (trigger, 2)):
        require([e["move"] for e in expected[t][1] if e["child"] == 32] == [move], case.name)
    first = next(t for t, (_, objects) in enumerate(expected) if any(e["child"] == 33 for e in objects))
    require(first == trigger + 1, case.name)
    return dict(id=case.name, select=choices, item=first, checked=result["checked"],
                replay=rollback, children=result["child_samples"], hits=case.contacts,
                original_sha256=sha256(json.dumps(expected, sort_keys=True).encode()).hexdigest())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--runner", type=Path, help="Corresponding peacock-moves-test binary if outside --build")
    cli.add_argument("--exe", type=Path, default=shots.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=shots.ROOT / "output/native-compare-deps")
    cli.add_argument("--data", type=Path, default=shots.ROOT / "runtime/data02")
    cli.add_argument("--out", type=Path, required=True)
    args = cli.parse_args()
    binary = args.runner or args.build / ("peacock-moves-test" + shots.EXT)
    digest = shots.digest(binary)
    cases = [c for c in shots.probes() if c.label.startswith("item-")]
    require(len(cases) == len({c.name for c in cases}) == 72
            and Counter((c.foe, c.side, c.right) for c in cases) ==
            {(foe, side, right): 9 for foe in ("peacock", "filia") for side in (0, 1) for right in (0, 1)},
            "item coverage")
    actual, rollback = shots.simulate(binary, args.data, cases)
    require(shots.simulate(binary, args.data, list(reversed(cases))) == (actual, rollback), "order dependence")
    dump = args.build / ("skullgirls-foit-dump" + shots.EXT)
    oracle = shots.Reference(args.exe, dump, args.data, args.modules)
    results = []
    for c in cases:
        results.append(check(oracle, c, actual[c.name], rollback[c.name]))
        if len(results) % 9 == 0:
            print(len(results), "item timelines checked", flush=True)
    totals = {key: sum(r[key] for r in results) for key in ("checked", "children", "replay", "hits")}
    require(totals["checked"] == 21624 and totals["replay"] == 20184, totals)
    require(shots.digest(binary) == digest, "host changed during replay")
    save_json(args.out, dict(simulator_sha256=digest, executable_sha256=shots.digest(args.exe),
                             dump_sha256=shots.digest(dump), table_sha256=shots.digest(args.data / "characters-foits.gfs"),
                             results=results, totals=totals))
    print(digest, totals)


if __name__ == "__main__":
    main()
