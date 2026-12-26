"""Record original Cat Call marker rescans without changing its inputs or slots."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import msfortune_head_cycle as cycle


def probe(oracle, case):
    scene = oracle.collision
    create, extra = scene.participants, scene.extra_fields
    events, rows = [], []

    def participants(*args):
        pair = create(*args)
        owner = pair[case["player"]-1]
        select, apply = owner.select, owner.apply_record

        def state():
            return dict(move=owner.current, timer=owner.slot(0xa8), marker=owner.slot(0x3a),
                        headless=owner.slot(0x8b), pose=owner.pose)

        def scan():
            before = state()
            record = select()
            if before["move"] == 161:
                events.append(dict(tick=len(rows), phase="select", before=before,
                                   after=state(), record=record))
            return record

        def record(index):
            before = state()
            result = apply(index)
            if before["move"] == 161:
                events.append(dict(tick=len(rows), phase="record", before=before,
                                   after=state(), record=index))
            return result

        owner.select, owner.apply_record = scan, record
        return pair

    def observe(first, second):
        owner = (first, second)[case["player"]-1]
        rows.append(dict(tick=len(rows), move=owner.current, timer=owner.slot(0xa8),
                         marker=owner.slot(0x3a), headless=owner.slot(0x8b)))
        return extra(first, second)

    scene.participants, scene.extra_fields = participants, observe
    try:
        frames = list(oracle.run_case(case))
    finally:
        scene.participants, scene.extra_fields = create, extra
    cycle.check(len(frames) == len(rows) == len(case["frames"]), "Incomplete marker probe")
    return dict(id=case["id"], rows=rows, events=events)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=cycle.ROOT / "build/roster-w57")
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--data", type=Path, default=cycle.ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=cycle.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=cycle.ROOT / "output/native-compare-deps")
    args = cli.parse_args(); args.fast = True
    cycle.roster_native.install()
    runner = cycle.runner
    dump = args.build / "skullgirls-foit-dump.exe"
    sources = runner.dependencies(args, dump, "msfortune")
    for path in (Path(__file__), Path(cycle.__file__)):
        sources[path.name] = runner.filia.digest(path)
    runner.init_oracle(args.exe, dump, args.data, args.modules, True)
    cases = [case for case in cycle.cases() if case["player"] == 1 and case["right"]
             and case["opponent"] == "filia" and case["recall_tick"] == 182]
    results = [probe(runner.oracle, case) for case in cases]
    runner.save(args.out, runner.encode(dict(reference_hashes=sources, inputs=cases, results=results)))
    for result in results:
        changes = [e for e in result["events"] if e["before"]["move"] != e["after"]["move"]
                   or e["before"]["timer"] != e["after"]["timer"]]
        print(result["id"], json.dumps(changes), flush=True)


if __name__ == "__main__":
    main()
