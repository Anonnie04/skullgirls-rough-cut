"""Original legal AED inputs around the same-tick vial meter grant."""
import argparse
from collections import Counter
import json
from pathlib import Path
import zlib

from filia_inventory import B, D, MP, HP, MK, HK, mirror
from valentine_default_controls import mixed_case, roster_native, runner
from roster_status import gameplay_match


def cases():
    for meter in (497.0, 497.5, 499.75, 500.0):
        for chord, vial in ((MP | MK, 184), (HP | HK, 185)):
            for player in (1, 2):
                for right in (True, False):
                    keys = [0] * 6 + [D, D | B, B | chord] + [0] * 2
                    frames = [[key, 0] if player == 1 else [0, key] for key in keys]
                    if right != (player == 1):
                        frames = [[mirror(a), mirror(b)] for a, b in frames]
                    balance = [500, 500]
                    balance[player-1] = meter
                    yield dict(id=f"valentine.vs-parasoul.p{player}.aed-{meter}-{chord}.meter.{'r' if right else 'l'}",
                               character="valentine", opponent="parasoul", player=player,
                               facing_right=right, gap=300, meter=balance, category="meter",
                               requires="", intent="move", expected_move=vial if meter<497.5 else 250, frames=frames)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, required=True)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--cache", type=Path, required=True)
    cli.add_argument("--data", type=Path, default=runner.ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=runner.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=runner.ROOT / "output/native-compare-deps")
    cli.add_argument("--verify-only", action="store_true")
    args = cli.parse_args()
    args.fast=True
    roster_native.install()
    runner.RosterReference.run_case=mixed_case
    runner.VERIFIED_OPPONENTS=(*runner.VERIFIED_OPPONENTS,"parasoul")
    trials=list(cases())
    dump=args.build/"skullgirls-foit-dump.exe"
    sources=runner.dependencies(args,dump,"valentine")
    for path in (Path(__file__),Path(__file__).with_name("valentine_default_controls.py")):
        sources[path.name]=runner.filia.digest(path)
    bank=args.cache/runner.key(sources);bank.mkdir(parents=True,exist_ok=True)
    args.out.mkdir(parents=True,exist_ok=True)
    results=[]
    for case in trials:
        path=bank/(runner.key(case)+".z")
        if not path.exists():
            if args.verify_only:raise ValueError("Missing original "+case["id"])
            if getattr(runner,"oracle",None) is None:
                runner.init_oracle(args.exe,dump,args.data,args.modules,True)
            runner.write_trace(runner.oracle,case,path)
        original,reason=runner.read_trace(path)
        row=dict(id=case["id"],initial=case["meter"][case["player"]-1],status="confirmed",
                 checked=len(original),expected_move=case["expected_move"])
        who="" if case["player"]==1 else "p2_"
        if reason or len(original)!=11 or original[8][who+"move"]!=case["expected_move"]:
            raise ValueError("Unconfirmed original AED boundary "+case["id"])
        row.update(original_move=original[8][who+"move"],original_file=path.as_posix(),
                   original_sha256=runner.filia.digest(path))
        results.append(row)
    report=dict(scope="Original-only legal AED prefix selection around the immediate vial grant; host recovery separate",
                reference_hashes=sources,reference_key=runner.key(sources),
                inputs_key=runner.key(trials),cases=len(trials),counts=Counter(r["status"]for r in results),
                checked=sum(r["checked"]for r in results),frames=352,
                results=results)
    target=args.out/"report.json"
    if args.verify_only:
        if json.loads(target.read_bytes())!=report:raise ValueError("Changed AED boundary report")
    else:runner.save(target,runner.encode(report))
    print(report["counts"],report["checked"],"AED boundary ticks")
    return int(any(r["status"]!="confirmed"for r in results))


if __name__=="__main__":
    raise SystemExit(main())
