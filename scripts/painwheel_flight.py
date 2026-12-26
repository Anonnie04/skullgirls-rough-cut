"""Legal point Flight direction, normal exits, cancel boundaries and timed recovery."""
import argparse
from collections import Counter
import json
from pathlib import Path
import zlib

from filia_inventory import B, D, F, HK, HP, LK, LP, MK, MP, PP, U
import roster_native

runner = roster_native.runner
ROOT = runner.ROOT
DIRECTIONS = {"neutral": 0, "forward": F, "back": B, "up": U, "down": D,
              "up-forward": U | F, "up-back": U | B, "down-forward": D | F, "down-back": D | B}


def cases():
    specs = []
    for entry in (200, 201):
        for name, direction in DIRECTIONS.items():
            specs.append(dict(family="direction", label=name, entry=entry, direction=direction,
                              action_tick=80, button=PP, expected_move=entry, length=320))
        for button, target in ((LP, 134), (MP, 137), (HP, 140), (LK, 135), (MK, 138), (HK, 141), (LP | LK, 159)):
            specs.append(dict(family="normal-exit", label=str(target), entry=entry, direction=0,
                              action_tick=40, button=button, expected_move=target, length=320))
        specs.append(dict(family="natural-end", label="timeout", entry=entry, direction=0,
                          action_tick=None, button=0, expected_move=entry, length=900))
    for tick in (8, 9, 17, 18, 19):
        specs.append(dict(family="cancel-boundary", label=str(tick), entry=200, direction=0,
                          action_tick=tick, button=PP, expected_move=200, length=900))
    for spec in specs:
        for player in (1, 2):
            for right in (True, False):
                actor = player - 1
                sign = 1 if right == (player == 1) else -1
                mirror = lambda keys: keys if sign > 0 else ((keys & ~3) | ((keys & 1) << 1) | ((keys & 2) >> 1))
                frames = [[0, 0] for _ in range(spec["length"])]
                command_tick = 4 if spec["entry"] == 200 else 12
                if spec["entry"] == 201:
                    for tick in range(4, 8):
                        frames[tick][actor] = U
                for tick, keys in enumerate((D, D | B, B | LK), command_tick):
                    frames[tick][actor] = mirror(keys)
                if spec["family"] == "direction":
                    for tick in range(32, 56):
                        frames[tick][actor] = mirror(spec["direction"])
                if spec["action_tick"] is not None:
                    frames[spec["action_tick"]][actor] |= spec["button"]
                yield dict(id=f"painwheel.vs-filia.p{player}.flight-{spec['entry']}-{spec['family']}-{spec['label']}.{'r' if right else 'l'}",
                           character="painwheel", opponent="filia", player=player, facing_right=right,
                           gap=1300, meter=[0, 0], source=109, primary_target=spec["expected_move"],
                           expected_move=spec["expected_move"], category="flight", intent="move", requires="",
                           spec=spec, frames=frames)


def sources(args):
    return dict(runner.dependencies(args, args.build / "skullgirls-foit-dump.exe", "painwheel"),
                **{Path(__file__).name: runner.filia.digest(Path(__file__))})


def configure(oracle):
    scene = oracle.collision
    fields = scene.extra_fields
    scene.extra_fields = lambda first, second: dict(fields(first, second), meter=first.slot(0x42),
                                                    p2_meter=second.slot(0x42))


def measure(oracle, case):
    rows, reason = [], None
    try:
        rows.extend(oracle.run_case(case))
    except runner.UnsupportedTransition as error:
        reason = str(error)
    return dict(frames=rows, reason=reason)


def outcome(case, original):
    rows = original["frames"]
    if original["reason"] or len(rows) != len(case["frames"]):
        return dict(positive=False, reason="incomplete original")
    who, other = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    spec = case["spec"]
    end = rows[-1]
    first = lambda move: next((i for i, row in enumerate(rows) if row[who + "move"] == move), None)
    flight = any(row[who + "move"] in (217, 218, 219) for row in rows)
    recovered = end[who + "move"] == 21 and not any(end[who + k] for k in ("holding", "stop", "y", "vy"))
    no_contact = all(not end[p + k] for p in (who, other) for k in ("hits", "blocked", "holding"))
    entered = first(spec["entry"]) is not None
    positive = entered and recovered and no_contact
    movement = None
    if spec["family"] == "direction":
        sign = 1 if case["facing_right"] == (case["player"] == 1) else -1
        dx = sign * (rows[55][who + "x"] - rows[31][who + "x"])
        dy = rows[55][who + "y"] - rows[31][who + "y"]
        direction = spec["direction"]
        expected_x = 1 if direction & F else -1 if direction & B else 0
        expected_y = 1 if direction & U else -1 if direction & D else 0
        movement = dict(dx=dx, dy=dy, expected_x=expected_x, expected_y=expected_y)
        valid_axis = lambda delta, expected: delta * expected > 0 if expected else delta == 0
        positive &= flight and valid_axis(dx, expected_x) and valid_axis(dy, expected_y)
    elif spec["family"] == "normal-exit":
        positive &= flight and first(spec["expected_move"]) == spec["action_tick"]
    elif spec["family"] == "cancel-boundary":
        if spec["action_tick"] == 8:
            positive &= first(208) is None and first(211) is not None and flight
        else:
            positive &= first(208) == max(18, spec["action_tick"])
    else:
        positive &= flight and first(211) is not None and first(208) is None
    return dict(positive=bool(positive), entered=entered, flight=flight, recovered=bool(recovered),
                no_contact=bool(no_contact), manual_end=first(208), timed_end=first(211), movement=movement,
                final_meter=[end["meter"], end["p2_meter"]])


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    runner.save(path, runner.encode(value))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--cache", type=Path, default=ROOT / "build/agent-painwheel/flight-original")
    cli.add_argument("--family", action="append", choices=("direction", "normal-exit", "natural-end", "cancel-boundary"))
    cli.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    cli.add_argument("--verify-only", action="store_true")
    args = cli.parse_args()
    args.fast = True
    roster_native.install()
    trials = [case for case in cases() if not args.family or case["spec"]["family"] in args.family]
    runner.validate(trials)
    deps = sources(args)
    bank = args.cache / runner.key(deps)
    bank.mkdir(parents=True, exist_ok=True)
    originals, files, oracle = {}, {}, None
    for index, case in enumerate(trials):
        path = bank / (runner.key(case) + ".z")
        if not path.is_file():
            if args.verify_only:
                raise ValueError("Missing original " + case["id"])
            if oracle is None:
                runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
                oracle = runner.oracle
                configure(oracle)
            original = measure(oracle, case)
            runner.save(path, zlib.compress(runner.encode(dict(case=case, original=original))))
            if original["reason"]:
                oracle = None
        cached = json.loads(zlib.decompress(path.read_bytes()))
        if cached["case"] != case:
            raise ValueError("Unrelated original " + case["id"])
        originals[case["id"]] = cached["original"]
        files[case["id"]] = dict(path=path.as_posix(), sha256=runner.filia.digest(path))
        if (index + 1) % 16 == 0:
            print("native", index + 1, "/", len(trials), flush=True)
    binary = args.build / "filia-trace.exe"
    binary_hash = runner.filia.digest(binary)
    if args.verify_only:
        load = lambda name: json.loads((args.out / name).read_bytes())
        if load("inputs.json") != trials:
            raise ValueError("Changed Flight inputs")
        actual, restored, reverse = (load(name) for name in ("host.json", "restored.json", "reverse.json"))
    else:
        actual = runner.host(binary, args.data, trials, False)
        restored = runner.host(binary, args.data, trials, True)
        reverse = runner.host(binary, args.data, list(reversed(trials)), False)
    if any(set(playback) != {case["id"] for case in trials} for playback in (actual, restored, reverse)):
        raise ValueError("Missing or unrelated Flight playback")
    results = []
    for case in trials:
        key = case["id"]
        ref = originals[key]
        row = runner.compare(case, actual[key], restored[key], ref["frames"], ref["reason"])
        row["witness"] = outcome(case, ref)
        if actual[key] != reverse[key]:
            row["order_difference"] = True
            row["status"] = "different"
        if row["status"] == "matched" and not row["witness"]["positive"]:
            row["status"] = "unreached"
        results.append(row)
    report = dict(fixture="legal Painwheel point Flight controls", cases=len(trials), simulator_sha256=binary_hash,
                  reference_hashes=deps, reference_key=bank.name, original_files=files,
                  inputs_sha256=runner.key(trials), host_sha256=runner.key(actual),
                  restored_sha256=runner.key(restored), reverse_sha256=runner.key(reverse),
                  counts=dict(Counter(row["status"] for row in results)),
                  checked=sum(row["checked"] for row in results), frames=sum(len(case["frames"]) for case in trials),
                  rollback_differences=sum("rollback" in row for row in results),
                  order_differences=sum("order_difference" in row for row in results),
                  original_positive=sum(row["witness"]["positive"] for row in results), results=results)
    if sources(args) != deps or runner.filia.digest(binary) != binary_hash:
        raise ValueError("Flight dependencies changed during comparison")
    if args.verify_only:
        if json.loads((args.out / "report.json").read_bytes()) != report:
            raise ValueError("Changed saved Flight report")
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
