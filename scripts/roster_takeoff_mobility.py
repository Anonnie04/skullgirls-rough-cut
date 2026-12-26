"""Compare unseeded double-jump inputs on the first airborne update."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
import zlib

from filia_inventory import U, mirror
from roster_inventory import CHARACTERS, DEFAULT_DATA, load_table
import roster_native
from roster_status import gameplay_match

runner = roster_native.runner
ROOT = runner.ROOT
EXT = ".exe" if sys.platform == "win32" else ""


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def frozen(path):
    rows = []
    for line in path.read_bytes().splitlines():
        if b".doublejump-neutral.movement." in line or b".jump-neutral.movement." in line:
            rows.append(json.loads(line))
    return rows


def cases(table, rows):
    slug = table["entity_name"].lower()
    names = {move["name"]: move["index"] for move in table["moves"]}
    chosen = [row for row in rows if row["character"] == slug and ".doublejump-neutral.movement." in row["id"]]
    kind = "frozen-doublejump"
    if not chosen:
        chosen = [row for row in rows if row["character"] == slug and ".jump-neutral.movement." in row["id"]]
        kind = "disabled-authored-doublejump" if "DoubleJump_Start" in names else "no-ordinary-doublejump-link"
    check(len(chosen) == 8, slug + " missing frozen eight-way movement cohort")
    expected = {(opponent, player, right) for opponent in (slug, "filia")
                for player in (1, 2) for right in (False, True)}
    check({(row["opponent"], row["player"], row["facing_right"]) for row in chosen} == expected,
          slug + " incomplete frozen movement assignments")
    for source in chosen:
        keys = [0]*4 + [U]*3 + [0, U] + [0]*100
        frames = [[key, 0] if source["player"] == 1 else [0, key] for key in keys]
        if source["facing_right"] != (source["player"] == 1):
            frames = [[mirror(a), mirror(b)] for a, b in frames]
        case = dict(source, id=source["id"].replace(".doublejump-neutral.", ".doublejump-takeoff.")
                    .replace(".jump-neutral.", ".doublejump-takeoff."), frames=frames,
                    probe="first-airborne-doublejump", command_tick=8, basis_case=source["id"],
                    basis_kind=kind, default_air_jumps=table["initial"][0x7c])
        if kind != "frozen-doublejump":
            # Preserve zero-ability defaults. These are negative attempts,
            # with destinations read by name from the installed table.
            case.update(source=names["JumpRise_N"], expected_move=names["DoubleJumpRise_N"],
                        primary_target=names.get("DoubleJump_Start", names["DoubleJumpRise_N"]))
        case.pop("source_move", None)
        yield case


def original(oracle, case):
    scene = oracle.collision
    create = scene.participants
    frames, selections, command = [], [], []

    def participants(*args):
        selections.clear(); command.clear()
        pair = create(*args)
        point = pair[case["player"]-1]
        select = point.select

        def observed():
            previous, available = point.current, point.slot(0x7c)
            record = select()
            tick = len(frames)
            if previous != point.current:
                selections.append([tick, previous, point.current])
            if tick == case["command_tick"]:
                command.append([previous, point.current, available, point.slot(0x7c)])
            return record

        point.select = observed
        return pair

    scene.participants = participants
    try:
        frames.extend(oracle.run_case(case))
    finally:
        scene.participants = create
    check(len(frames) == len(case["frames"]), case["id"] + " incomplete original")
    return dict(frames=frames, selections=selections, command=command)


def read_json(path):
    return json.loads(zlib.decompress(path.read_bytes()))


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    runner.save(path, zlib.compress(runner.encode(value)))


def run(args):
    binary, dump = (args.build / (name + EXT) for name in ("filia-trace", "skullgirls-foit-dump"))
    simulator = runner.filia.digest(binary)
    rows = frozen(args.frozen)
    source_hash = runner.filia.digest(args.frozen)
    reports, all_cases, counts = {}, [], Counter()
    for slug in args.character or CHARACTERS:
        table = load_table(slug, dump, args.data)
        inputs = list(cases(table, rows))
        runner.validate(inputs)
        sources = runner.dependencies(args, dump, slug)
        sources[Path(__file__).name] = runner.filia.digest(Path(__file__))
        sources["frozen-inputs"] = source_hash
        bank_key = runner.key(sources)
        folder = args.out / slug
        folder.mkdir(parents=True, exist_ok=True)
        input_path = folder / "inputs.jsonl"
        encoded = b"".join(runner.encode(case)+b"\n" for case in inputs)
        if args.verify_only:
            check(input_path.read_bytes() == encoded, slug + " changed input cohort")
            normal, restored = (read_json(folder / (name + ".z")) for name in ("normal", "restored"))
        else:
            runner.save(input_path, encoded)
            normal = runner.host(binary, args.data, inputs, False)
            restored = runner.host(binary, args.data, inputs, True)
            write_json(folder / "normal.z", normal)
            write_json(folder / "restored.z", restored)
        results, oracle = [], None
        for case in inputs:
            path = args.cache / slug / bank_key / (runner.key(case) + ".z")
            if path.is_file():
                native = read_json(path)
            else:
                check(not args.verify_only and not args.cached, "Missing original " + case["id"])
                if oracle is None:
                    runner.init_oracle(args.exe, dump, args.data, args.modules, True)
                    oracle = runner.oracle
                native = original(oracle, case)
                write_json(path, native)
            check(len(native["frames"]) == len(case["frames"]) and native["command"],
                  "Missing original command update " + case["id"])
            result = runner.compare(case, normal[case["id"]], restored[case["id"]], native["frames"], None)
            result.update(selections=native["selections"], command=native["command"],
                          reference_file=path.as_posix(), reference_sha256=runner.filia.digest(path))
            results.append(result)
        report = dict(character=slug, simulator_sha256=simulator, reference_hashes=sources,
                      reference_key=bank_key, inputs_sha256=runner.key(inputs), cases=len(inputs),
                      frames=sum(len(case["frames"]) for case in inputs),
                      checked=sum(row["checked"] for row in results), counts=Counter(row["status"] for row in results),
                      rollback_differences=sum("rollback" in row for row in results),
                      playback_sha256={name: runner.filia.digest(folder / (name+".z")) for name in ("normal", "restored")},
                      results=results)
        path = folder / "report.json"
        if args.verify_only:
            check(json.loads(path.read_bytes()) == report, "Changed report " + slug)
        else:
            runner.save(path, runner.encode(report))
        reports[slug] = report
        all_cases.extend(inputs)
        counts.update(report["counts"])
        first = next((row.get("first") for row in results if row.get("first")), None)
        print(slug, dict(report["counts"]), report["checked"], "ticks", first or "", flush=True)
    check(runner.filia.digest(binary) == simulator, "Host changed during mobility comparison")
    check(runner.filia.digest(args.frozen) == source_hash, "Frozen inputs changed during mobility comparison")
    summary = dict(simulator_sha256=simulator, frozen_inputs_sha256=source_hash,
                   inputs_sha256=runner.key(all_cases), cases=len(all_cases), counts=counts,
                   checked=sum(row["checked"] for row in reports.values()),
                   rollback_differences=sum(row["rollback_differences"] for row in reports.values()),
                   reference_keys={slug: report["reference_key"] for slug, report in reports.items()})
    path = args.out / "summary.json"
    if args.verify_only:
        check(json.loads(path.read_bytes()) == summary, "Changed mobility summary")
    else:
        runner.save(path, runner.encode(summary))
    print(dict(counts), summary["checked"], "ticks", flush=True)
    return int(not all(gameplay_match(row) for report in reports.values() for row in report["results"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--frozen", type=Path, default=ROOT / "build/agent-coverage/p10/all.jsonl")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--character", choices=CHARACTERS, action="append")
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--cached", action="store_true")
    args = parser.parse_args()
    args.fast = True
    roster_native.install()
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
