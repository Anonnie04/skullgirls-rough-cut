"""Legal high Scythe grounded misses and airborne captures against original x86."""
import argparse
from collections import Counter
import json
from pathlib import Path
import zlib

from filia_inventory import B, D, F, HK, U
import painwheel_scythe_reference as reference
import roster_native

runner = roster_native.runner
ROOT = runner.ROOT


def cases():
    for family, command_delay, jump_tick in (("grounded", 0, None), ("rising-high", 0, 0),
                                             ("rising-low", 0, 12), ("takeoff", 0, 16),
                                             ("falling", 20, 0)):
        for player in (1, 2):
            for right in (True, False):
                actor, target = player - 1, 2 - player
                forward = F if right == (player == 1) else B
                frames = [[0, 0] for _ in range(562)]
                for tick, keys in enumerate((D, D | forward, forward | HK), 4 + command_delay):
                    frames[tick][actor] = keys
                if jump_tick is not None:
                    for tick in range(jump_tick, jump_tick + 6):
                        frames[tick][target] = U
                yield dict(id=f"painwheel.vs-filia.p{player}.scythe-{family}.{'r' if right else 'l'}",
                           character="painwheel", opponent="filia", player=player, facing_right=right,
                           family=family, gap=118, meter=[100, 100], source=109, primary_target=189,
                           expected_move=189, category="contact", intent="miss" if jump_tick is None else "throw",
                           requires="", frames=frames)


def sources(args):
    result = runner.dependencies(args, args.build / "skullgirls-foit-dump.exe", "painwheel")
    for path in (Path(__file__), Path(reference.__file__)):
        result[path.name] = runner.filia.digest(path)
    return result


def measure(oracle, captures, case):
    rows, reason = [], None
    try:
        rows.extend(oracle.run_case(case))
    except runner.UnsupportedTransition as error:
        reason = str(error)
    return dict(frames=rows, captures=list(captures), reason=reason)


def outcome(case, original):
    rows, captured = original["frames"], original["captures"]
    if original["reason"] or len(rows) != len(case["frames"]):
        return dict(positive=False, reason="incomplete original")
    who, other = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    end = rows[-1]
    recovered = (end[who + "move"] == 21 and end[other + "move"] == 20 and
                 not any(end[p + k] for p in (who, other) for k in ("stop", "holding", "y", "vy")))
    entered = any(row[who + "move"] == 189 for row in rows)
    if case["family"] == "grounded":
        positive = (entered and recovered and not captured and not end[who + "hits"] and
                    not end[who + "blocked"] and not end[other + "hits"] and
                    all(row[p + "life"] == 15500 for row in rows for p in (who, other)) and
                    end[who + "meter"] == 102.5 and end[other + "meter"] == 100)
    else:
        expected_velocity = captured and (captured[0]["target_vy"] < 0 if case["family"] == "falling"
                                         else captured[0]["target_vy"] > 0)
        positive = (entered and recovered and len(captured) == 1 and expected_velocity and
                    captured[0]["target_y"] > 0 and end[who + "hits"] > 0 and not end[who + "blocked"] and
                    end[other + "life"] == 14100 and any(row[who + "holding"] for row in rows))
    return dict(positive=bool(positive), entered=entered, recovered=bool(recovered), captures=captured,
                hits=end[who + "hits"], blocks=end[who + "blocked"], final_target_life=end[other + "life"],
                final_meter=[end["meter"], end["p2_meter"]])


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    runner.save(path, runner.encode(value))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--cache", type=Path, default=ROOT / "build/agent-painwheel/scythe-original")
    cli.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    cli.add_argument("--verify-only", action="store_true")
    args = cli.parse_args()
    args.fast = True
    roster_native.install()
    trials = list(cases())
    runner.validate(trials)
    deps = sources(args)
    bank = args.cache / runner.key(deps)
    bank.mkdir(parents=True, exist_ok=True)
    originals, files, oracle = {}, {}, None
    for case in trials:
        path = bank / (runner.key(case) + ".z")
        if not path.is_file():
            if args.verify_only:
                raise ValueError("Missing original " + case["id"])
            if oracle is None:
                runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
                oracle = runner.oracle
                pair, captures = reference.configure(oracle)
            original = measure(oracle, captures, case)
            runner.save(path, zlib.compress(runner.encode(dict(case=case, original=original))))
            if original["reason"]:
                oracle = None
        cached = json.loads(zlib.decompress(path.read_bytes()))
        if cached["case"] != case:
            raise ValueError("Unrelated original " + case["id"])
        originals[case["id"]] = cached["original"]
        files[case["id"]] = dict(path=path.as_posix(), sha256=runner.filia.digest(path))
    binary = args.build / "filia-trace.exe"
    binary_hash = runner.filia.digest(binary)
    if args.verify_only:
        load = lambda name: json.loads((args.out / name).read_bytes())
        if load("inputs.json") != trials:
            raise ValueError("Changed legal Scythe inputs")
        actual, restored, reverse = (load(name) for name in ("host.json", "restored.json", "reverse.json"))
    else:
        actual = runner.host(binary, args.data, trials, False)
        restored = runner.host(binary, args.data, trials, True)
        reverse = runner.host(binary, args.data, list(reversed(trials)), False)
    if any(set(playback) != {c["id"] for c in trials} for playback in (actual, restored, reverse)):
        raise ValueError("Missing or unrelated Scythe playback")
    results = []
    for case in trials:
        key = case["id"]
        original = originals[key]
        row = runner.compare(case, actual[key], restored[key], original["frames"], original["reason"])
        row["witness"] = outcome(case, original)
        if actual[key] != reverse[key]:
            row["order_difference"] = True
            row["status"] = "different"
        if row["status"] == "matched" and not row["witness"]["positive"]:
            row["status"] = "unreached"
        results.append(row)
    report = dict(fixture="legal Painwheel high Scythe response selection", cases=len(trials),
                  simulator_sha256=binary_hash, reference_hashes=deps, reference_key=bank.name,
                  original_files=files, counts=dict(Counter(row["status"] for row in results)),
                  inputs_sha256=runner.key(trials), host_sha256=runner.key(actual),
                  restored_sha256=runner.key(restored), reverse_sha256=runner.key(reverse),
                  checked=sum(row["checked"] for row in results), frames=sum(len(c["frames"]) for c in trials),
                  rollback_differences=sum("rollback" in row for row in results),
                  order_differences=sum("order_difference" in row for row in results),
                  original_positive=sum(row["witness"]["positive"] for row in results), results=results)
    if sources(args) != deps or runner.filia.digest(binary) != binary_hash:
        raise ValueError("Scythe dependencies changed during comparison")
    if args.verify_only:
        if json.loads((args.out / "report.json").read_bytes()) != report:
            raise ValueError("Changed saved Scythe report")
    else:
        for name, value in (("inputs.json", trials), ("host.json", actual), ("restored.json", restored),
                            ("reverse.json", reverse), ("report.json", report)):
            save(args.out / name, value)
    print(report["counts"], report["checked"], "ticks;", report["original_positive"], "witnessed outcomes")
    for row in results:
        if row["status"] != "matched":
            first = row.get("first") or {}
            print(row["id"], row["status"], row.get("reason"), first.get("tick"),
                  first.get("differences"), row["witness"])
    return int(report["counts"] != {"matched": len(trials)})


if __name__ == "__main__":
    raise SystemExit(main())
