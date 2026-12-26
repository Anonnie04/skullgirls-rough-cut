"""Legal immediate QCF controls for the public Cerebella lunge fixture."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import zlib

from filia_inventory import D, F, LP, MP, HP, mirror
import roster_native
from roster_status import gameplay_match

runner = roster_native.runner


def cases():
    for strength, button in enumerate((LP, MP, HP)):
        for gap in (400, 1300):
            for player in (1, 2):
                for right in (True, False):
                    keys = [D, D | F, F | button] + [0] * 180
                    frames = [[k, 0] if player == 1 else [0, k] for k in keys]
                    if right != (player == 1):
                        frames = [[mirror(a), mirror(b)] for a, b in frames]
                    yield dict(id=f"cerebella.vs-filia.p{player}.lunge-{strength}-{gap}.special.{'r' if right else 'l'}",
                               character="cerebella", opponent="filia", player=player,
                               facing_right=right, gap=gap, meter=[0, 0], category="special",
                               intent="hit" if gap == 400 else "miss", requires="",
                               expected_move=187 + strength * 2, frames=frames)


def observations(case, rows):
    who, other = ("", "p2_") if case["player"] == 1 else ("p2_", "")
    target = case["expected_move"]
    return dict(entry=next((i for i, r in enumerate(rows) if r[who + "move"] == target), None),
                active=[i for i, r in enumerate(rows) if r[who + "move"] == 192 and r[who + "eligible"]],
                hits=rows[-1][who + "hits"], damage=15500-rows[-1][other + "life"],
                final_moves=[rows[-1][s + "move"] for s in (who, other)])


def run(args):
    batch = list(cases())
    runner.validate(batch)
    binary, dump = (args.build / n for n in ("filia-trace.exe", "skullgirls-foit-dump.exe"))
    sha = runner.filia.digest(binary)
    sources = runner.dependencies(args, dump, "cerebella")
    sources[Path(__file__).name] = runner.filia.digest(Path(__file__))
    bank = args.cache / runner.key(sources)
    bank.mkdir(parents=True, exist_ok=True)
    args.out.mkdir(parents=True, exist_ok=True)
    if args.verify_only:
        saved = json.loads(zlib.decompress((args.out / "inputs.z").read_bytes()))
        if saved != batch:
            raise ValueError("Changed inputs")
        normal, restored = (json.loads(zlib.decompress((args.out / (n + ".z")).read_bytes()))
                            for n in ("normal", "restored"))
    else:
        normal, restored = (runner.host(binary, args.data, batch, restore) for restore in (False, True))
        for name, value in (("inputs", batch), ("normal", normal), ("restored", restored)):
            runner.save(args.out / (name + ".z"), zlib.compress(runner.encode(value)))
    results = []
    for case in batch:
        path = bank / (runner.key(case) + ".z")
        if not path.is_file():
            if args.cached or args.verify_only:
                raise ValueError("Missing original " + case["id"])
            if getattr(runner, "oracle", None) is None:
                runner.init_oracle(args.exe, dump, args.data, args.modules, True)
            runner.write_trace(runner.oracle, case, path)
        original, stopped = runner.read_trace(path)
        if stopped or len(original) != len(case["frames"]):
            raise ValueError("Incomplete original " + case["id"])
        proof = observations(case, original)
        strength = (case["expected_move"] - 187) // 2
        if (proof["entry"] != 2 or not proof["active"] or
                proof["hits"] != int(case["gap"] == 400) or
                proof["damage"] != ((900, 1150, 1400)[strength] if case["gap"] == 400 else 0) or
                proof["final_moves"] != [20, 20]):
            raise ValueError("Unexpected original control " + case["id"] + " " + repr(proof))
        row = runner.compare(case, normal[case["id"]], restored[case["id"]], original, None)
        row.update(original_sha256=runner.filia.digest(path), original=proof,
                   host=observations(case, normal[case["id"]]))
        results.append(row)
        if not gameplay_match(row):
            print(case["id"], row.get("first"), flush=True)
    if runner.filia.digest(binary) != sha:
        raise ValueError("Host changed")
    report = dict(simulator_sha256=sha, reference_key=runner.key(sources), reference_hashes=sources,
                  inputs_key=runner.key(batch), cases=len(batch), frames=sum(map(lambda c: len(c["frames"]), batch)),
                  counts=Counter(r["status"] for r in results),
                  rollback_differences=sum("rollback" in r for r in results), results=results)
    if args.verify_only:
        if json.loads((args.out / "report.json").read_bytes()) != report:
            raise ValueError("Saved report changed")
    else:
        runner.save(args.out / "report.json", runner.encode(report))
    print(dict(report["counts"]), report["frames"], "frames", flush=True)
    return int(not all(map(gameplay_match, results)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("build", "out", "cache"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    p.add_argument("--exe", type=Path, default=runner.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    p.add_argument("--modules", type=Path, default=runner.ROOT / "output/native-compare-deps")
    p.add_argument("--cached", action="store_true")
    p.add_argument("--verify-only", action="store_true")
    args = p.parse_args()
    args.fast = True
    roster_native.install()
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
