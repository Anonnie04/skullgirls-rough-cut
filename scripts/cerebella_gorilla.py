"""Legal GorillaThrow spacing, capture, release and recovery comparisons."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import zlib

from filia_inventory import B, F, D, LP, LK, mirror
from roster_command_meter import configure, install, PHASE
import roster_native
from roster_status import gameplay_match

runner = roster_native.runner
ROOT = runner.ROOT


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def cases():
    # No actor state is forced: these are actual quarter-circle-back inputs
    # followed by enough neutral time for both fighters to recover naturally.
    for gap, intent in ((95, "miss"), (300, "throw"), (900, "miss")):
        for opponent in ("cerebella", "filia"):
            for player in (1, 2):
                for right in (True, False):
                    keys = [0] * 4 + [D, D | B, B | LP | LK] + [0] * 393
                    dummy = [0] * 400
                    keys[300:310] = [B] * 10
                    dummy[300:310] = [F] * 10
                    frames = [[a, b] if player == 1 else [b, a] for a, b in zip(keys, dummy, strict=True)]
                    if right != (player == 1):
                        frames = [[mirror(a), mirror(b)] for a, b in frames]
                    yield dict(id=f"cerebella.vs-{opponent}.p{player}.gorilla-{gap}.throw.{'r' if right else 'l'}",
                               character="cerebella", opponent=opponent, player=player, facing_right=right,
                               gap=gap, meter=[0, 0], category="throw", intent=intent, requires="",
                               source=20, primary_target=166, expected_move=166, frames=frames)


def observed(case, rows):
    who, other = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    held = [i for i, row in enumerate(rows) if row[who + "holding"]]
    release = next((i for i in range(1, len(rows)) if rows[i-1][who + "holding"] and
                    not rows[i][who + "holding"]), None)
    quiet = rows[299]
    # Both actors receive new movement inputs only after quiet recovery.
    controls = {side: any(row[side + "move"] in (26, 27, 28, 29, 30, 31)
                         if side == who or case["opponent"] == "cerebella" else
                         row[side + "move"] in (25, 26, 27, 28, 29, 30)
                         for row in rows[300:320]) for side in (who, other)}
    hits = [[i, r[who + "hits"], r[other + "life"]] for i, r in enumerate(rows)
            if i and (r[who + "hits"] != rows[i-1][who + "hits"] or
                      r[other + "life"] != rows[i-1][other + "life"])]
    successful = (bool(held) and release is not None and
                  all(any(row[who + "move"] == target for row in rows) for target in (167, 168, 169))
                  and rows[-1][who + "hits"] == 2 and rows[-1][other + "life"] == 13200)
    recovered = (quiet[who + "move"] == quiet[other + "move"] == 20 and
                 rows[-1][who + "move"] == rows[-1][other + "move"] == 20 and
                 not rows[-1][who + "holding"] and not rows[-1][other + "holding"] and all(controls.values()))
    return dict(held=held, release=release, hits=hits, success=successful, recovered=recovered,
                quiet_moves=[quiet[who + "move"], quiet[other + "move"]], controls=list(controls.values()),
                end_moves=[rows[-1][who + "move"], rows[-1][other + "move"]])


def run(args):
    batch = list(cases())
    runner.validate(batch)
    binary, dump = (args.build / name for name in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    simulator = runner.filia.digest(binary)
    sources = runner.dependencies(args, dump, "cerebella")
    for filename in (__file__, configure.__code__.co_filename):
        path = Path(filename)
        sources[path.name] = runner.filia.digest(path)
    key = runner.key(sources)
    bank = args.cache / key
    bank.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.verify_only:
        check(json.loads(zlib.decompress((args.out / "inputs.z").read_bytes())) == batch, "Saved inputs changed")
        normal, restored = (json.loads(zlib.decompress((args.out / (name + ".z")).read_bytes()))
                            for name in ("normal", "restored"))
    else:
        normal, restored = (runner.host(binary, args.data, batch, restore) for restore in (False, True))
        for name, value in (("inputs", batch), ("normal", normal), ("restored", restored)):
            runner.save(args.out / (name + ".z"), zlib.compress(runner.encode(value)))
    results, confirmations = [], []
    for case in batch:
        native_file = bank / (runner.key(case) + ".z")
        if not native_file.is_file():
            check(not args.verify_only and not args.cached, "Missing original " + case["id"])
            if getattr(runner, "oracle", None) is None:
                runner.init_oracle(args.exe, dump, args.data, args.modules, True)
                configure(runner.oracle)
            runner.write_trace(runner.oracle, case, native_file)
        native, reason = runner.read_trace(native_file)
        check(not reason and len(native) == 400, "Incomplete original " + case["id"])
        proof = observed(case, native)
        check(proof["success"] == (case["intent"] == "throw"), "Unexpected original outcome " + case["id"])
        check(proof["recovered"], "Original did not recover and accept both controls " + case["id"])
        row = runner.compare(case, normal[case["id"]], restored[case["id"]], native, None)
        row.update(original_sha256=runner.filia.digest(native_file), original=proof,
                   host=observed(case, normal[case["id"]]))
        results.append(row)
        if not gameplay_match(row):
            print(case["id"], row.get("first", {}).get("tick"),
                  row.get("first", {}).get("differences"), flush=True)
        if proof["success"]:
            confirmations.append(case["id"])
    check(runner.filia.digest(binary) == simulator, "Host changed during comparison")
    counts = Counter(r["status"] for r in results)
    report = dict(character="cerebella", simulator_sha256=simulator, reference_key=key,
                  reference_hashes=sources, observation_phase=PHASE, inputs_key=runner.key(batch),
                  cases=len(batch), frames=400 * len(batch), checked=sum(r["checked"] for r in results),
                  counts=counts, original_positive=confirmations,
                  rollback_differences=sum("rollback" in r for r in results), results=results)
    if args.verify_only:
        check(json.loads((args.out / "report.json").read_bytes()) == report, "Saved report changed")
    else:
        runner.save(args.out / "report.json", runner.encode(report))
    print(dict(counts), report["checked"], "ticks;", len(confirmations), "original captures", flush=True)
    return int(not all(map(gameplay_match, results)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("build", "out", "cache"):
        parser.add_argument("--" + flag, type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--cached", action="store_true")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    args.fast = True
    install()
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
