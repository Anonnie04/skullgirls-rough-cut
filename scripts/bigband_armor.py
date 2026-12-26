"""Legal Brass Knuckles armor contacts, retaliation and recovery against original x86 execution."""
import argparse
from collections import Counter
import json
from pathlib import Path
import zlib

from filia_inventory import B, D, F, LP, MP, HP, mirror
import bigband_armor_reference as armor
import painwheel_armor_reference as temporary
import roster_native

runner = roster_native.runner
ROOT = runner.ROOT


def cases():
    for opponent in ("bigband", "filia"):
        for strength, button, target in (("light", LP, 177), ("medium", MP, 178), ("heavy", HP, 179)):
            for family in ("unopposed", "jab"):
                active = [0] * 300
                dummy = [0] * 300
                active[4:40] = [D | B] * 36
                active[40] = F | button
                if family == "jab":
                    dummy[36] = LP
                for player in (1, 2):
                    for right in (True, False):
                        frames = []
                        for a, b in zip(active, dummy, strict=True):
                            if right != (player == 1):
                                a, b = mirror(a), mirror(b)
                            frames.append([a, b] if player == 1 else [b, a])
                        yield dict(id=f"bigband.vs-{opponent}.p{player}.brass-{strength}-{family}.armor.{'r' if right else 'l'}",
                                   character="bigband", opponent=opponent, player=player, facing_right=right,
                                   strength=strength, family=family, frames=frames, meter=[0, 0], gap=95,
                                   source=21, primary_target=target, expected_move=180,
                                   category="armor", intent="move", requires="")


def sources(args):
    result = runner.dependencies(args, args.build / "skullgirls-foit-dump.exe", "bigband")
    for path in (Path(__file__), Path(armor.__file__), Path(temporary.__file__)):
        result[path.name] = runner.filia.digest(path)
    return result


def measure(oracle, pair, case):
    rows, witness, reason = [], [], None
    try:
        for row in oracle.run_case(case):
            point = pair[case["player"]-1]
            rows.append(dict(row))
            witness.append(dict(tick=row["tick"], move=point.current, armor=point.slot(0x7b),
                                strength=point.slot(0xa8), life=point.slot(0x40), meter=point.slot(0x42)))
    except runner.UnsupportedTransition as error:
        reason = str(error)
    return dict(frames=rows, witness=witness, reason=reason)


def outcome(case, original):
    rows, witness = original["frames"], original["witness"]
    if original["reason"] or len(rows) != len(case["frames"]) or len(witness) != len(rows):
        return dict(positive=False, reason="incomplete original")
    prefix, enemy = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    end = rows[-1]
    recovered = (end[prefix+"move"] == 21 and end[enemy+"move"] == (21 if case["opponent"] == "bigband" else 20)
                 and not any(end[p+key] for p in (prefix, enemy) for key in ("stop", "y", "vy", "holding")))
    entered = rows[40][prefix+"move"] == 180 and witness[40]["strength"] == (case["primary_target"]-177)
    incoming = [i for i in range(1, len(rows)) if rows[i][enemy+"hits"] > rows[i-1][enemy+"hits"]]
    retaliation = [i for i in range(1, len(rows)) if rows[i][prefix+"hits"] > rows[i-1][prefix+"hits"]]
    absorbed = False
    if case["family"] == "unopposed":
        positive = entered and recovered and not incoming and len(retaliation) == 1
    elif case["strength"] == "light":
        positive = (entered and recovered and len(incoming) == 1 and not retaliation
                    and rows[incoming[0]][prefix+"move"] not in armor.BRASS
                    and witness[incoming[0]-1]["armor"] == 0)
    else:
        if len(incoming) == 1:
            tick = incoming[0]
            absorbed = (rows[tick][prefix+"move"] in armor.BRASS and witness[tick-1]["armor"] > 0
                        and witness[tick]["armor"] == witness[tick-1]["armor"]-1
                        and witness[tick]["life"] < witness[tick-1]["life"])
        positive = (entered and recovered and absorbed and len(retaliation) == 1
                    and incoming[0] < retaliation[0])
    return dict(positive=bool(positive), entered=bool(entered), recovered=bool(recovered),
                absorbed=bool(absorbed), incoming=incoming, retaliation=retaliation,
                final_life=end[prefix+"life"], final_opponent_life=end[enemy+"life"])


def comparisons(trials, originals, actual, restored, reverse):
    results = []
    for case in trials:
        key = case["id"]
        original = originals[key]
        row = runner.compare(case, actual[key], restored[key], original["frames"], original["reason"])
        row["witness"] = outcome(case, original)
        if actual[key] != reverse[key]:
            row.update(order_difference=True, status="different")
        if row["status"] == "matched" and not row["witness"]["positive"]:
            row.update(status="unreached", outcome_error="original did not demonstrate the requested legal Brass Knuckles path")
        results.append(row)
    return results


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    runner.save(path, runner.encode(value))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--cache", type=Path, default=ROOT / "build/agent-bigband/armor-original")
    cli.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    cli.add_argument("--verify-only", action="store_true")
    cli.add_argument("--opponent", choices=("bigband", "filia"), action="append")
    cli.add_argument("--limit", type=int)
    args = cli.parse_args()
    args.fast = True
    roster_native.install()
    trials = [c for c in cases() if not args.opponent or c["opponent"] in args.opponent][:args.limit]
    runner.validate(trials)
    deps = sources(args)
    bank = args.cache / runner.key(deps)
    bank.mkdir(parents=True, exist_ok=True)
    binary = args.build / "filia-trace.exe"
    digest = runner.filia.digest(binary)
    oracle = pair = None
    originals, files = {}, {}
    for case in trials:
        key = case["id"]
        path = bank / (runner.key(case) + ".z")
        if not path.is_file():
            if args.verify_only:
                raise ValueError("Missing original " + key)
            if oracle is None:
                runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
                oracle = runner.oracle
                pair = armor.configure(oracle)
                fields = oracle.collision.extra_fields
                def meters(first, second):
                    return {**fields(first, second), "meter": first.slot(0x42), "p2_meter": second.slot(0x42)}
                oracle.collision.extra_fields = meters
            original = measure(oracle, pair, case)
            if original["reason"]:
                oracle = pair = None
            runner.save(path, zlib.compress(runner.encode(dict(case=case, original=original))))
        cached = json.loads(zlib.decompress(path.read_bytes()))
        if cached["case"] != case:
            raise ValueError("Unrelated original " + key)
        originals[key] = cached["original"]
        files[key] = dict(path=path.as_posix(), sha256=runner.filia.digest(path))
        print(key, len(originals[key]["frames"]), originals[key]["reason"], flush=True)
    if args.verify_only:
        load = lambda name: json.loads((args.out / name).read_bytes())
        if load("inputs.json") != trials:
            raise ValueError("Changed saved Brass Knuckles inputs")
        actual, restored, reverse = (load(name) for name in ("host.json", "restored.json", "reverse.json"))
    else:
        actual = runner.host(binary, args.data, trials, False)
        restored = runner.host(binary, args.data, trials, True)
        reverse = runner.host(binary, args.data, list(reversed(trials)), False)
    expected_ids = {c["id"] for c in trials}
    if any(set(playback) != expected_ids for playback in (actual, restored, reverse)):
        raise ValueError("Missing or unrelated Brass Knuckles playback")
    rows = comparisons(trials, originals, actual, restored, reverse)
    report = dict(character="bigband", fixture="legal Brass Knuckles armor contacts", cases=len(trials),
                  full_panel=len(trials) == 48, opponents=sorted({c["opponent"] for c in trials}),
                  simulator_sha256=digest, reference_hashes=deps,
                  reference_key=bank.name, original_files=files, inputs_sha256=runner.key(trials),
                  host_sha256=runner.key(actual), restored_sha256=runner.key(restored), reverse_sha256=runner.key(reverse),
                  counts=Counter(row["status"] for row in rows), checked=sum(row["checked"] for row in rows),
                  frames=sum(len(c["frames"]) for c in trials), rollback_differences=sum("rollback" in row for row in rows),
                  order_differences=sum("order_difference" in row for row in rows),
                  original_positive=sum(row["witness"]["positive"] for row in rows), results=rows)
    if sources(args) != deps or runner.filia.digest(binary) != digest:
        raise ValueError("Brass Knuckles dependencies changed during comparison")
    if args.verify_only:
        if json.loads((args.out / "report.json").read_bytes()) != report:
            raise ValueError("Changed Brass Knuckles report")
    else:
        for name, value in (("inputs.json", trials), ("host.json", actual), ("restored.json", restored),
                            ("reverse.json", reverse), ("report.json", report)):
            save(args.out / name, value)
    print(dict(report["counts"]), report["checked"], "ticks;", report["original_positive"], "positive original paths")
    for row in rows:
        if row["status"] != "matched":
            first = row.get("first") or {}
            print(row["id"], row["status"], row.get("reason"), first.get("tick"),
                  first.get("differences"), row["witness"])
    return int(report["counts"] != {"matched": len(trials)})


if __name__ == "__main__":
    raise SystemExit(main())
