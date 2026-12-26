"""Keep heavy Bunny contact failures strict in a no-tag positive control."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

import marie_bunny_solo as solo
import marie_bunny_team as team


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--build',type=Path,default=team.ROOT/'build/marie-accept-c61')
    cli.add_argument('--data',type=Path,default=team.ROOT/'runtime/data02')
    cli.add_argument('--exe',type=Path,default=team.ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe')
    cli.add_argument('--modules',type=Path,default=team.ROOT/'output/native-compare-deps')
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--host',type=Path,action='append',required=True)
    cli.add_argument('--host-pins',type=Path,action='append',required=True)
    cli.add_argument('--limit',type=int)
    args=cli.parse_args();args.fast=True;args.out.mkdir(parents=True,exist_ok=True)
    if len(args.host)!=len(args.host_pins):raise ValueError('Each observer requires its own source/input seal')
    paths=[Path(__file__),Path(team.__file__),Path(solo.__file__),Path(team.objects.__file__),
           Path(team.entities.__file__),Path(team.categories.__file__),Path(team.team_native_handoff.__file__),
           team.ROOT/'scripts/roster_team.py',team.ROOT/'scripts/filia_team.py',
           team.ROOT/'scripts/filia_reference.py',team.ROOT/'scripts/roster_reference.py',team.ROOT/'scripts/roster_fast.py']
    dump=args.build/'skullgirls-foit-dump.exe'
    dependencies=lambda:{**team.runner.dependencies(args,dump),**{p.name:team.sha(p) for p in paths}}
    sources=dependencies();oracle=team.FastRosterReference(args.exe,dump,args.data,args.modules)
    rows=[]
    matrix=[(p,r,o,2) for p in (1,2) for r in (False,True) for o in ('marie','filia')]
    for p,r,o,s in matrix[:args.limit or len(matrix)]:
        try:row=solo.measure(oracle,p,r,o,s)
        except Exception as exc:
            row=dict(id=f'marie.vs-{o}.p{p}.bunny-solo-2.{"r" if r else "l"}',player=p,right=r,
                     opponent=o,strength=s,**oracle.marie_progress,confirmed=False,
                     status='unsupported' if isinstance(exc,team.UnsupportedTransition) else 'error',reason=str(exc))
        rows.append(row);print(row['id'],row['status'],flush=True)
    if sources!=dependencies():raise RuntimeError('Native contact inputs changed during measurement')
    report=dict(sources=sources,cases=len(rows),ticks=sum(len(v['rows']) for v in rows),results=rows,
                counts=Counter(v['status'] for v in rows))
    (args.out/'original.json').write_bytes(team.runner.encode(report))
    failures=0
    for binary,pins in zip(args.host,args.host_pins,strict=True):
        team.verify_host_pins(pins,binary)
        requests=[' '.join(map(str,[r['id'],r['player'],int(r['right']),r['opponent'],len(r['keys']),80,*r['keys']])) for r in rows if 'keys' in r]
        run=subprocess.run([binary,args.data],input='\n'.join(requests)+'\n',capture_output=True,text=True)
        team.verify_host_pins(pins,binary)
        log=args.out/(binary.stem+'.log');log.write_text(run.stdout+run.stderr,encoding='utf-8')
        host=team.read_host(run.stdout,{r['id']:r for r in rows if 'keys' in r});results=[]
        for r in rows:
            if r['id'] not in host:results.append(dict(id=r['id'],status=r['status'],reason=r.get('reason')));continue
            h=host[r['id']];graded=team.comparison(r,h)
            final=h['rows'][-1]
            positive=all(v['active']==0 for v in h['rows']) and final['move']==21 and not final['count']
            graded['host_positive']=positive
            graded['status']=(r['status'] if r['status']!='confirmed' else 'different' if
                graded['physics_differences'] or graded['animation_differences'] or h['rollback_differences'] or not positive else 'matched')
            results.append(graded)
        comparison=dict(cases=len(results),counts=Counter(v['status'] for v in results),results=results,
                        host_sha256=team.sha(binary),host_pins_sha256=team.sha(pins),
                        host_log_sha256=team.sha(log),native_sha256=team.sha(args.out/'original.json'))
        (args.out/(binary.stem+'.json')).write_bytes(team.runner.encode(comparison))
        print(binary.stem,comparison['counts'],flush=True)
        failures+=run.returncode!=0 or any(v['status']!='matched' for v in results)
    return int(bool(failures))


if __name__=='__main__':raise SystemExit(main())
