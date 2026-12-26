"""Finish a Headrone bank with a fresh x86 process for each remaining input.

Successful prior original records are retained only when every scoped
dependency and input identity still agrees. Failed raw records remain in
the prior report and are replaced only by a new complete execution.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

import robofortune_team_heads as probe


def worker(task):
    args,case=task
    oracle=probe.FastRosterReference(args.exe,args.build/"skullgirls-foit-dump.exe",args.data,args.modules)
    oracle.native.set_floor(64)
    row=probe.measure(oracle,*case)
    if row["status"]!="unsupported":
        problem=probe.original_problem(row)
        row["status"]="unreached" if problem else "confirmed" if row["heads"] else "confirmed_control"
        if problem:row["reason"]=problem
    return row


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build",type=Path,default=probe.ROOT/"build/roster-w57")
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--prior",type=Path)
    cli.add_argument("--data",type=Path,default=probe.ROOT/"runtime/data02")
    cli.add_argument("--exe",type=Path,default=probe.ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules",type=Path,default=probe.ROOT/"output/native-compare-deps")
    cli.add_argument("--jobs",type=int,default=2)
    args=cli.parse_args();args.fast=True
    def dependencies():
        sources=probe.runner.dependencies(args,args.build/"skullgirls-foit-dump.exe","robofortune")
        for p in (Path(probe.__file__),Path(probe.team_native_handoff.__file__),Path(probe.children.__file__),
                  probe.ROOT/"scripts/roster_team.py",probe.ROOT/"scripts/filia_team.py"):
            sources[p.name]=probe.sha(p)
        return sources
    sources=dependencies()
    old=json.loads(args.prior.read_bytes()) if args.prior else dict(
        scope="Original owner and child clocks through regular tag, including original child contacts",
        sources=sources,cases=0,full_panel=False,counts={},ticks=0,results=[])
    probe.validate_original(old,sources,full=False)
    retained={(r["player"],r["right"],r["heads"],r["opponent"]):r
              for r in old["results"] if r["status"] in ("confirmed","confirmed_control")}
    missing=[c for c in probe.matrix() if c not in retained]
    args.out.mkdir(parents=True,exist_ok=True)
    def save():
        ordered=[retained[c] for c in probe.matrix() if c in retained]
        report=dict(scope=old["scope"],sources=sources,cases=len(ordered),full_panel=len(ordered)==24,
            counts=Counter(r["status"] for r in ordered),ticks=sum(len(r["rows"]) for r in ordered),
            isolated_worker_driver=probe.sha(__file__),prior_report_sha256=probe.sha(args.prior) if args.prior else None,results=ordered)
        (args.out/"report.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
        return report
    print("Retained",len(retained),"complete original inputs; measuring",len(missing),"with isolated x86 instances",flush=True)
    with ProcessPoolExecutor(max_workers=args.jobs,max_tasks_per_child=1) as pool:
        for row in pool.map(worker,[(args,c) for c in missing]):
            retained[(row["player"],row["right"],row["heads"],row["opponent"])]=row
            print(row["id"],row["status"],row.get("reason"),flush=True)
            save()
    report=save();probe.validate_original(report,sources)
    if sources!=dependencies():raise ValueError("Native dependencies changed during measurement")
    print(report["counts"],report["ticks"],flush=True)
    return int(any(r["status"] not in ("confirmed","confirmed_control") for r in report["results"]))


if __name__=="__main__":raise SystemExit(main())
