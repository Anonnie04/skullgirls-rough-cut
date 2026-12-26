"""Compare Cerebella's residual command branches with original x86 selectors."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import zlib

from filia_inventory import B, F, D, U, LP, MP, HP, LK, MK, HK, mirror
from parasoul_transition_audit import host, trace
import roster_native
from roster_first_pass import save_json, save_rows
from roster_status import gameplay_match

runner = roster_native.runner
ROOT = runner.ROOT


def trial(name, source, target, display, keys, *, gap=95, tail=160, dummy=(), category="movement"):
    """Keep the same actor-relative input in all eight eligible assignments."""
    active = keys + [0] * tail
    defender = list(dummy) + [0] * (len(active) - len(dummy))
    for opponent in ("cerebella", "filia"):
        for player in (1, 2):
            for right in (True, False):
                frames = [[a, b] if player == 1 else [b, a] for a, b in zip(active, defender, strict=True)]
                if right != (player == 1):
                    frames = [[mirror(a), mirror(b)] for a, b in frames]
                yield dict(id=f"cerebella.vs-{opponent}.p{player}.select-{name}.{category}.{'r' if right else 'l'}",
                           character="cerebella", opponent=opponent, player=player, facing_right=right,
                           meter=[500, 500], gap=gap, requires="", intent="move", category=category,
                           source=source, source_move=source, primary_target=target,
                           expected_move=display, frames=frames)


def generate():
    idle = [0] * 4
    yield from trial("strict", 38, 33, 36, idle + [B, 0, B] + [0] * 5 + [F, 0, F])
    for name, target, display, direction in (("f", 34, 36, 0), ("b", 35, 38, B)):
        yield from trial("lenient-" + name, 98, target, display, idle + [LP, MP | HP | direction])
    for name, target, direction in (("f", 45, U | F), ("n", 46, U), ("b", 47, U | B)):
        yield from trial("launcher-" + name, 111, target, 56,
                         idle + [D | HP] + [direction] * 45, category="contact")
    yield from trial("back-kara", 98, 136, 136, idle + [B | LP, B | LP | LK], category="contact", tail=240)
    jump = idle + [U] * 4
    yield from trial("air-kara", 113, 148, 147, jump + [LP, LP | LK], dummy=jump,
                     category="contact", tail=240)
    yield from trial("glide-release", 128, 129, 132, jump + [HP] * 25, gap=1300)
    # Charge from a genuine standing state. Separate startup and loop scans
    # so a visible Kanchou successor cannot stand in for its selected branch.
    for stage, delay, source in (("start", 0, 197), ("loop", 20, 198)):
        for label, target, display, button in (("stop", 199, 199, LK), ("kanchou-k", 201, 203, MK),
                                               ("kanchou-p", 202, 203, MP), ("butt", 217, 217, HK),
                                               ("showtime", 209, 209, LP | LK)):
            yield from trial(f"run-{stage}-{label}", source, target, display,
                             idle + [B] * 47 + [F | LK] + [0] * delay + [button],
                             gap=1300, category="special", tail=260)


def original(args, bank, case):
    path = bank / (runner.key(case) + ".z")
    if path.is_file():
        cached = json.loads(zlib.decompress(path.read_bytes()))
        if cached.get("inputs") != runner.key(case):
            raise ValueError("Unrelated original input " + case["id"])
        return cached["frames"], cached["events"]
    if args.cached:
        raise ValueError("Missing original input " + case["id"])
    if getattr(runner, "oracle", None) is None:
        runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
    frames, events, _ = trace(runner.oracle, case)
    payload = dict(inputs=runner.key(case), frames=frames, events=events)
    runner.save(path, zlib.compress(runner.encode(payload)))
    return frames, events


def result(case, direct, restored, frames, events):
    if len(frames) != len(case["frames"]):
        raise ValueError("Incomplete original " + case["id"])
    row = runner.compare(case, direct, restored, frames, None)
    # Raw native scans identify an input dispatcher even when its first
    # record immediately enters another move on the same simulation tick.
    selected = any(source == case["source"] and target == case["primary_target"]
                   for _, source, target in events)
    row.update(original=runner.key(frames), selections=events, target_selected=selected)
    if row["status"] == "matched" and not selected:
        row.update(status="unreached", outcome_error="original did not select requested source and destination")
    return row


def run(args):
    binary = args.build / "filia-trace.exe"
    dump = args.build / "skullgirls-foit-dump.exe"
    dependencies = runner.dependencies(args, dump, "cerebella")
    for filename in (__file__, host.__code__.co_filename):
        path = Path(filename)
        dependencies[path.name] = runner.filia.digest(path)
    reference_key = runner.key(dependencies)
    bank = args.cache / reference_key
    bank.mkdir(parents=True, exist_ok=True)
    cases = [c for c in generate() if not args.family or c["id"].split(".")[3][7:] in args.family]
    runner.validate(cases)
    if args.verify_only:
        args.cached = True
        saved = list(map(json.loads, (args.out / "inputs.jsonl").read_bytes().splitlines()))
        if saved != cases:
            raise ValueError("Saved input cohort changed")
    else:
        save_rows(args.out / "inputs.jsonl", cases)
        for folder in ("normal", "restored"):
            (args.out / folder).mkdir(parents=True, exist_ok=True)
    digest = runner.filia.digest(binary)
    rows = []
    for offset in range(0, len(cases), 8):
        batch = cases[offset:offset + 8]
        if args.verify_only:
            def playback(folder):
                return {c["id"]: json.loads(zlib.decompress((args.out / folder / (c["id"] + ".z")).read_bytes()))
                        for c in batch}
            normal, restored = playback("normal"), playback("restored")
        else:
            normal = host(binary, args.data, batch, False)
            restored = host(binary, args.data, batch, True)
        for case in batch:
            frames, events = original(args, bank, case)
            if not args.verify_only:
                runner.save(args.out / "normal" / (case["id"] + ".z"),
                            zlib.compress(runner.encode(normal[case["id"]])))
                runner.save(args.out / "restored" / (case["id"] + ".z"),
                            zlib.compress(runner.encode(restored[case["id"]])))
            row = result(case, normal[case["id"]], restored[case["id"]], frames, events)
            rows.append(row)
            if not gameplay_match(row):
                print(case["id"], row.get("first", {}).get("differences"), flush=True)
        print(batch[0]["id"].split(".")[3], dict(Counter(r["status"] for r in rows[-8:])), flush=True)
    if runner.filia.digest(binary) != digest:
        raise ValueError("Host executable changed during replay")
    report = dict(character="cerebella", simulator_sha256=digest,
                  reference_key=reference_key, reference_hashes=dependencies, inputs_key=runner.key(cases),
                  original_cache=bank.as_posix(),
                  cases=len(cases), frames=sum(len(c["frames"]) for c in cases),
                  checked=sum(row["checked"] for row in rows), counts=Counter(row["status"] for row in rows),
                  confirmed_branches=sum(r["target_selected"] and r["status"] == "matched" for r in rows),
                  rollback_differences=sum("rollback" in r for r in rows), results=rows)
    if args.verify_only:
        if json.loads((args.out / "report.json").read_bytes()) != report:
            raise ValueError("Saved comparison report changed")
    else:
        save_json(args.out / "report.json", report)
    print(dict(report["counts"]), report["checked"], "ticks", flush=True)
    return int(not all(map(gameplay_match, rows)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--family", action="append")
    parser.add_argument("--cached", action="store_true")
    parser.add_argument("--verify-only", action="store_true",
                        help="Recompute the report from saved original, ordinary and restored observations")
    args = parser.parse_args()
    args.fast = True
    roster_native.install()
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
