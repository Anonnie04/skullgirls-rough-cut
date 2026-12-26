"""No-tag input control for the independently measured Marie Bunny team panel."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

import marie_bunny_team as team


def matrix():
    return [(p,r,o,0) for p in (1,2) for r in (False,True) for o in ("marie","filia")]


def positive(row):
    return (len(row["rows"]) == len(row["keys"]) and not row["handoffs"]
            and row["created"].count(33) == 1
            and all(r["active"] == 0 and r["point"] == 1 for r in row["rows"])
            and row["rows"][-1]["move"] == 21 and not row["rows"][-1]["children"])


def validate(report,sources,full=True):
    if report['sources']!=sources:raise ValueError('Changed no-tag native fixture')
    rows=report['results'];actual=[(r['player'],r['right'],r['opponent'],r['strength']) for r in rows]
    if actual!=matrix()[:len(actual)] or full and actual!=matrix():raise ValueError('Incomplete no-tag matrix')
    if report['cases']!=len(rows) or report['ticks']!=sum(len(r['rows']) for r in rows):raise ValueError('Changed no-tag counts')
    if report['counts']!=Counter(r['status'] for r in rows):raise ValueError('Changed no-tag grades')
    for r in rows:
        if r['status'] not in ('confirmed','unreached','unsupported','error'):raise ValueError('Unknown native grade')
        if [v['tick'] for v in r['rows']]!=list(range(len(r['rows']))):raise ValueError('Noncontiguous no-tag timeline')
        if r['status']=='confirmed' and (not r['confirmed'] or not positive(r)):raise ValueError('Unconfirmed no-tag control')
        if 'keys' in r:
            masks=team.keys(r['strength']);masks[90]=masks[440]=0
            if not r['right']:masks=list(map(team.mirror,masks))
            if masks!=r['keys']:raise ValueError('Changed no-tag physical input')
    return rows


def measure(oracle, player, right, opponent, strength):
    ordinary = team.keys

    def solo_keys(value):
        masks = ordinary(value)
        masks[90] = masks[440] = 0
        return masks

    team.keys = solo_keys
    try:
        row = team.measure(oracle, player, right, opponent, strength)
    finally:
        team.keys = ordinary
    row["id"] = row["id"].replace("bunny-tag", "bunny-solo")
    row["control"] = "same physical inputs with only the two tag chords removed"
    row["confirmed"] = positive(row)
    row["status"] = "confirmed" if row["confirmed"] else "unreached"
    return row


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=team.ROOT / "build/marie-accept-c61")
    cli.add_argument("--data", type=Path, default=team.ROOT / "runtime/data02")
    cli.add_argument("--exe", type=Path, default=team.ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--modules", type=Path, default=team.ROOT / "output/native-compare-deps")
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--host", type=Path, required=True)
    cli.add_argument("--host-pins", type=Path)
    cli.add_argument("--reference", type=Path)
    cli.add_argument("--limit", type=int)
    args = cli.parse_args();args.fast=True;args.out.mkdir(parents=True,exist_ok=True)
    dump=args.build/"skullgirls-foit-dump.exe"
    paths=[Path(__file__),Path(team.__file__),Path(team.objects.__file__),Path(team.entities.__file__),
           Path(team.categories.__file__),Path(team.team_native_handoff.__file__),
           team.ROOT/'scripts/roster_team.py',team.ROOT/'scripts/filia_team.py',
           team.ROOT/'scripts/filia_reference.py',team.ROOT/'scripts/roster_reference.py',team.ROOT/'scripts/roster_fast.py']
    dependencies=lambda:{**team.runner.dependencies(args,dump),**{p.name:team.sha(p) for p in paths}}
    sources=dependencies()
    oracle=None if args.reference else team.FastRosterReference(args.exe,dump,args.data,args.modules)
    rows=validate(json.loads(args.reference.read_bytes()),sources,not args.limit) if args.reference else []
    for p,r,o,s in ([] if args.reference else matrix()[:args.limit or len(matrix())]):
        try:
            row=measure(oracle,p,r,o,s)
        except Exception as exc:
            row=dict(id=f"marie.vs-{o}.p{p}.bunny-solo-{s}.{'r' if r else 'l'}",
                     player=p,right=r,opponent=o,strength=s,**oracle.marie_progress,
                     status="unsupported" if isinstance(exc,team.UnsupportedTransition) else "error",reason=str(exc),confirmed=False)
        rows.append(row);print(row['id'],row['status'],flush=True)
    report=dict(sources=sources,cases=len(rows),ticks=sum(len(r['rows']) for r in rows),
                results=rows,counts=Counter(r['status'] for r in rows))
    validate(report,sources,not args.limit)
    if dependencies()!=sources:raise RuntimeError('Original no-tag dependencies changed during measurement')
    (args.out/'original.json').write_bytes(team.runner.encode(report))
    if args.host_pins:team.verify_host_pins(args.host_pins,args.host)
    requests=[" ".join(map(str,[r["id"],r["player"],int(r["right"]),r["opponent"],len(r["keys"]),80,*r["keys"]])) for r in rows if "keys" in r]
    run=subprocess.run([args.host,args.data],input="\n".join(requests)+"\n",text=True,capture_output=True)
    if args.host_pins:team.verify_host_pins(args.host_pins,args.host)
    (args.out/"host.log").write_text(run.stdout+run.stderr,encoding="utf-8")
    host=team.read_host(run.stdout,{r['id']:r for r in rows if 'keys' in r})
    results=[]
    for r in rows:
        if r['id'] not in host:
            results.append(dict(id=r['id'],status=r['status'],reason=r.get('reason')));continue
        a=host[r['id']];graded=team.comparison(r,a)
        f=a['rows'][-1]
        host_positive=(all(v['active']==0 for v in a['rows']) and f['move']==21 and not f['count'])
        graded['host_positive']=host_positive
        graded['status']=(r['status'] if r['status']!='confirmed' else 'different' if
                          graded['physics_differences'] or graded['animation_differences'] or
                          a['rollback_differences'] or not host_positive else 'matched')
        results.append(graded)
    comparison=dict(cases=len(results),host_sha256=team.sha(args.host),host_log_sha256=team.sha(args.out/'host.log'),
                    native_sha256=team.sha(args.out/'original.json'),results=results,
                    counts=Counter(r['status'] for r in results))
    if args.host_pins:comparison['host_pins_sha256']=team.sha(args.host_pins)
    (args.out/'comparison.json').write_bytes(team.runner.encode(comparison))
    print(comparison['counts'],flush=True)
    return int(run.returncode!=0 or any(r['status']!='matched' for r in results))


if __name__ == "__main__":
    raise SystemExit(main())
