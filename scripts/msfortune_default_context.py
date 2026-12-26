"""Measure legal head detach/recovery/recall contexts for the default fixture.

This panel validates point commands, facing and headless resource continuity.
The paired native fixture does not model Head Spike's friendly strike against
its own head; it is not a complete self-contact or rendered-pixel comparison.
"""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path

from filia_inventory import U, HP
import msfortune_head_cycle as head


def cases():
    for route in ("spike", "bowl"):
        keys = ([0]*4+[U]*4+[0]*12+[head.D,head.D|head.B,head.B|HP]+[0]*187
                if route == "spike" else [0]*4+[head.D,head.D|head.B,head.B|head.LP]+[0]*203)
        keys += [head.D,head.D|head.B,head.B|head.LP]+[head.LP]*149+[0]*100
        for player in (1,2):
            for right in (False,True):
                x = 500 if right else 1200
                controls = keys if right else list(map(head.mirror, keys))
                yield dict(id=f"msfortune.vs-filia.p{player}.legal-{route}-recall.{'r' if right else 'l'}",
                           character="msfortune",opponent="filia",player=player,right=right,
                           facing_right=right if player==1 else not right,
                           x=x if player==1 else x+(750 if right else -750),gap=750,
                           meter=[500,500],source=21,primary_target=160,expected_move=160,
                           requires="",category="head-cycle",intent="move",recall_tick=212,
                           hold=150,route=route,frames=[[key,0] if player==1 else [0,key] for key in controls])


def outcome(case, native):
    rows, point = native["witness"], native["frames"]
    prefix = "" if case["player"]==1 else "p2_"
    opener = 167 if case["route"]=="spike" else 164
    if not any(row["owner_move"]==opener for row in rows[:210]):
        return "The legal opener was not reached"
    if not any(row["headless"]==1 for row in rows[:210]):
        return "The legal opener did not detach the head"
    if (rows[209]["owner_move"] != 21 or rows[209]["headless"] != 1 or
            point[209][prefix+"facing"] != int(case["right"])):
        return "Recovery did not preserve headedness and the declared original facing"
    if rows[212]["owner_move"] != 160:
        return "QCB+LP did not enter recall at the command tick"
    if rows[-1]["headless"] != 0 or rows[-1]["head_move"] != 0 or rows[-1]["owner_move"] != 21:
        return "Held recall did not reattach and recover"


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build",type=Path,default=head.ROOT/"build/roster-w57")
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--cache",type=Path,required=True)
    cli.add_argument("--data",type=Path,default=head.ROOT/"runtime/data02")
    cli.add_argument("--exe",type=Path,default=head.ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules",type=Path,default=head.ROOT/"output/native-compare-deps")
    cli.add_argument("--verify-only",action="store_true")
    args=cli.parse_args();args.fast=True
    head.roster_native.install();runner=head.runner
    sources=runner.dependencies(args,args.build/"skullgirls-foit-dump.exe","msfortune")
    for path in (Path(__file__),Path(head.__file__),Path(head.stage_meter.__code__.co_filename)):
        sources[path.name]=runner.filia.digest(path)
    key=runner.key(sources);trials=list(cases());runner.validate(trials)
    encoded=b"".join(runner.encode(case)+b"\n" for case in trials)
    args.out.mkdir(parents=True,exist_ok=True)
    if args.verify_only:
        head.check((args.out/"inputs.jsonl").read_bytes()==encoded,"Changed legal controls")
    else:runner.save(args.out/"inputs.jsonl",encoded)
    oracle=None;results=[]
    for case in trials:
        path=args.cache/key/(runner.key(case)+".z")
        if path.is_file():native=head.packed(path)
        else:
            head.check(not args.verify_only,"Missing legal original")
            if oracle is None:
                runner.init_oracle(args.exe,args.build/"skullgirls-foit-dump.exe",args.data,args.modules,True)
                oracle=runner.oracle
            native=head.original(oracle,case);head.save(path,native)
        issue=outcome(case,native);prefix="" if case["player"]==1 else "p2_"
        before=native["frames"][209]
        results.append(dict(id=case["id"],status="unreached" if issue else "measured",outcome_error=issue,
                            checked=len(native["witness"]),precall_x=before[prefix+"x"],
                            precall_facing=before[prefix+"facing"],reference_file=path.as_posix(),
                            reference_sha256=runner.filia.digest(path)))
    report=dict(character="msfortune",scope="legal point/headless command context; friendly self-contact excluded",
                cases=len(trials),checked=sum(row["checked"] for row in results),inputs_sha256=runner.key(trials),
                reference_key=key,reference_hashes=sources,counts=Counter(row["status"] for row in results),results=results)
    if args.verify_only:head.check(json.loads((args.out/"report.json").read_bytes())==report,"Changed context report")
    else:runner.save(args.out/"report.json",runner.encode(report))
    print(report["counts"],report["checked"],"ticks",flush=True)
    for row in results:print(row["id"],row["precall_x"],row["precall_facing"],row["outcome_error"],flush=True)
    return int(any(row["outcome_error"] for row in results))


if __name__=="__main__":raise SystemExit(main())
