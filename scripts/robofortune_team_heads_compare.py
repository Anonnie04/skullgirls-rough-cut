"""Compare resource round trips without hiding stricter object-clock differences."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

import robofortune_team_heads as probe
import robofortune_team_heads_bank as bank


def compare(original,text,code):
    strict=probe.compare_host(original,text,code)
    parsed=probe.parse_host(text)
    for source,result in zip(original,strict,strict=True):
        if source["status"] not in ("confirmed","confirmed_control"):continue
        frames=parsed[source["id"]]["rows"]
        free=next((dict(tick=a["tick"],original=a["free"],host=b["free"])
                   for a,b in zip(source["rows"],frames,strict=True) if a["free"]!=b["free"]),None)
        retained=next((dict(tick=a["tick"],original=a["heads"],host=b["heads"])
                      for a,b in zip(source["rows"][:source["spend"]],frames[:source["spend"]],strict=True)
                      if a["heads"]!=b["heads"]),None)
        milestones=[]
        for tick in (source["first_tag"]-1,source["spend"]-3,len(frames)-1):
            native,host=source["rows"][tick],frames[tick]
            same=(all(native[k]==host[k] for k in ("free","heads")) and
                  host["active"]==0 and host["complete"]==1 and host["move"]==21)
            milestones.append(dict(tick=tick,matched=same,free=host["free"],heads=host["heads"]))
        reached=not source["heads"] or any(f["branches"]&(1<<14) for f in frames[source["spend"]:])
        result.update(free_counter_first=free,retained_heads_first=retained,resource_milestones=milestones,
            resource_roundtrip=free is None and retained is None and all(m["matched"] for m in milestones) and reached)
    return strict


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build",type=Path,default=probe.ROOT/"build/roster-w57")
    cli.add_argument("--reference",type=Path,required=True)
    cli.add_argument("--host",type=Path,required=True)
    cli.add_argument("--host-manifest",type=Path,required=True)
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--data",type=Path,default=probe.ROOT/"runtime/data02")
    cli.add_argument("--exe",type=Path,default=probe.ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules",type=Path,default=probe.ROOT/"output/native-compare-deps")
    cli.add_argument("--verify-only",action="store_true")
    args=cli.parse_args();args.fast=True
    sources=probe.runner.dependencies(args,args.build/"skullgirls-foit-dump.exe","robofortune")
    for p in (Path(probe.__file__),Path(probe.team_native_handoff.__file__),Path(probe.children.__file__),
              probe.ROOT/"scripts/roster_team.py",probe.ROOT/"scripts/filia_team.py"):
        sources[p.name]=probe.sha(p)
    original=json.loads(args.reference.read_bytes())
    cohort=probe.validate_original(original,sources)
    if original.get("isolated_worker_driver")!=probe.sha(bank.__file__):
        raise ValueError("Changed isolated native driver")
    args.out.mkdir(parents=True,exist_ok=True)
    identities={str(p):probe.sha(p) for p in (args.reference,args.host,args.host_manifest,Path(__file__))}
    log=args.out/"host.log";error=args.out/"host.stderr";output=args.out/"comparison.json"
    if args.verify_only:
        saved=json.loads(output.read_bytes())
        if saved["identities"]!=identities or saved["host_log_sha256"]!=probe.sha(log):
            raise ValueError("Changed reference, binary, source manifest, comparator or host output")
        text=log.read_text();code=saved["exit_code"]
    else:
        requests=[]
        for r in cohort:
            requests.append(" ".join(map(str,[r["id"],r["player"],int(r["right"]),r["opponent"],r["heads"],
                r["first_tag"],len(r["keys"]),*r["keys"]]))+"\n")
        run=subprocess.run([args.host,args.data],input="".join(requests),text=True,capture_output=True,timeout=900)
        text=run.stdout;code=run.returncode;log.write_text(text);error.write_text(run.stderr)
    results=compare(cohort,text,code)
    report=dict(identities=identities,host_log_sha256=probe.sha(log),exit_code=code,cases=len(results),
        counts=Counter(r["status"] for r in results),resource_roundtrips=Counter("matched" if r.get("resource_roundtrip") else "different" for r in results),
        checked=sum(r.get("checked",0) for r in results),restored=sum(r.get("restored",0) for r in results),
        strict_object_timing_open=any(r["status"]!="matched" for r in results),results=results)
    if args.verify_only:
        if report!=saved:raise ValueError("Altered saved comparison")
    else:output.write_text(json.dumps(report,indent=2)+"\n")
    if identities!={str(p):probe.sha(p) for p in (args.reference,args.host,args.host_manifest,Path(__file__))}:
        raise ValueError("Inputs changed during comparison")
    print("Strict:",dict(report["counts"]),"resources:",dict(report["resource_roundtrips"]),report["checked"],report["restored"],flush=True)
    return int(any(r["status"]!="matched" for r in results))


if __name__=="__main__":raise SystemExit(main())
