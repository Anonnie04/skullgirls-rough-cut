"""Audit hidden command and meter paths in the installed x86 image."""

from __future__ import annotations

import argparse
import importlib
import json
from pathlib import Path

from filia_reference import UnsupportedTransition
from roster_inventory import DEFAULT_DATA, ROOT, VERIFIED_OPPONENTS, load_table
from roster_reference import RosterReference
from roster_scenarios import generate_scenarios

runner = importlib.import_module("compare-roster")

# A record within the command's first tick can earn meter and immediately
# yield to a super, so a final per-tick snapshot alone cannot certify it.
PATHS = {
    "parasoul": {"s.Phalanx": ("s.WK", 0, 0)},
    "peacock": {"s.PeacockLaser": ("s.BangFlag", 0, 0),
                "s.FatMan": ("s.LittleBoy_L_ForReal", 2, 1)},
}


def measure(ref, case, moves):
    frames, records = [], []
    create = ref.collision.participants

    def participants(*args):
        pair = create(*args)
        point = pair[case["player"] - 1]
        dispatch = point.apply_record

        def record(index):
            before = point.slot(0x42)
            dispatch(index)
            records.append(dict(tick=len(frames), move=point.current, name=moves[point.current]["name"],
                                record=index, before=before, after=point.slot(0x42)))

        point.apply_record = record
        return pair

    ref.collision.participants = participants
    try:
        frames.extend(ref.run_case(case))
    finally:
        ref.collision.participants = create
    return records


def check(case, path, expected):
    source, index, delay = expected
    edge = len(case["frames"]) - 4
    boundary = case.get("control_meter", case["meter"][case["player"] - 1])
    fallback = next((r for r in path if r["name"] == source and r["record"] == index), None)
    super_entry = next((r for r in path if r["move"] == case["expected_move"]), None)
    if "control_id" not in case:
        return super_entry is not None and super_entry["tick"] == edge and super_entry["before"] == boundary
    if not fallback or fallback["tick"] != edge + delay or not fallback["before"] < fallback["after"]:
        return False
    if fallback["before"] != case["meter"][case["player"] - 1]:
        return False
    if case["intent"] == "reject":
        return super_entry is None and fallback["after"] < boundary
    return (super_entry is not None and super_entry["tick"] == fallback["tick"] and
            super_entry["before"] == fallback["after"] >= boundary and path.index(fallback) < path.index(super_entry))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--build", type=Path, default=ROOT / "build/parity-release")
    parser.add_argument("--out", type=Path, default=ROOT / "build/roster-meter-audit")
    parser.add_argument("--fresh", action="store_true")
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    dump = args.build / ("skullgirls-foit-dump" + runner.EXT)
    ref = None
    errors = 0
    for slug, paths in PATHS.items():
        table = load_table(slug, dump, args.data)
        moves = table["moves"]
        cases = [r for r in generate_scenarios(table, include_meter_paths=True)
                 if r["category"] == "meter-path" and moves[r["primary_target"]]["name"] in paths]
        if not cases or len(cases) != len(paths) * 16 * (1 + len(VERIFIED_OPPONENTS)):
            raise ValueError(f"Missing threshold, gain, rejection or zero input for {slug}")
        inputs = runner.dependencies(args, dump, slug)
        inputs[Path(__file__).name] = runner.filia.digest(Path(__file__))
        key = runner.key([inputs, cases])
        output = args.out / f"{slug}.json"
        previous = {} if args.fresh or not output.exists() else json.loads(output.read_bytes())
        cached = (previous.get("key") == key and
                  all("records" in previous["results"].get(c["id"], {}) for c in cases))
        if not cached and ref is None:
            ref = RosterReference(args.exe, dump, args.data, args.modules)
            runner.configure(ref)
        results = {}
        for case in cases:
            ident = case["id"]
            try:
                records = previous["results"][ident]["records"] if cached else measure(ref, case, moves)
                target = moves[case["primary_target"]]["name"]
                reached = check(case, records, paths[target])
                if "control_id" in case:
                    reached &= results[case["control_id"]]["verified"]
                results[ident] = dict(records=records, verified=reached)
            except UnsupportedTransition as error:
                results[ident] = dict(verified=False, reason=str(error))
        count = sum(r["verified"] for r in results.values())
        errors += len(results) - count
        print(slug, count, "/", len(results), "original selector paths", "cached" if cached else "fresh")
        doc = dict(key=key, dependencies=inputs, verified=count, total=len(results), results=results)
        runner.save(output, json.dumps(doc, indent=2, allow_nan=False).encode())
    return int(errors > 0)


if __name__ == "__main__":
    raise SystemExit(main())
