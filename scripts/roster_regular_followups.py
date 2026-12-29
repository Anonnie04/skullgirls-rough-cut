"""Compare incoming tag lifecycles, including original camera and body separation."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import parasoul_regular_tags as native
from roster_fast import FastRosterReference
from roster_inventory import ROOT

FIELDS = ('move','pose','record','left','role','rank','meter','x','y','vx','vy','facing')


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe'
    dump=ROOT/'build/roster-c64-firstpass/skullgirls-foit-dump.exe'
    data=ROOT/'runtime/data02'
    sources={str(p):digest(p) for p in (exe,dump,args.binary,Path(__file__),Path(native.__file__))}
    oracle=FastRosterReference(exe,dump,data,ROOT/'output/native-compare-deps')
    oracle.native.set_floor(64)
    for name,target in (('umbrella',513),('marie',473)):
        folder=args.out/name;folder.mkdir(parents=True,exist_ok=True)
        results=[];verified=[]
        for side in (0,1):
            for right in (False,True):
                case=f'{name}.regular.p{side+1}.{"r" if right else "l"}'
                masks=[0]*180;masks[30]=288
                if name=='marie':masks[70]=16
                native.enemy_keys=lambda t:8 if name=='marie' and 85<=t<90 else 0
                original=native.measure(oracle,side+1,right,'filia',teammate=name,
                                        masks=masks,separate=True)
                (folder/(case+'.native.json')).write_text(json.dumps(original),encoding='utf8')
                line=f'{case} filia {name} {side} {int(right)} 1600 {len(masks)} '
                line+=' '.join(f'{a} {b}' for a,b in zip(masks,original['enemy_keys']))+'\n'
                (folder/(case+'.input.txt')).write_text(line,encoding='utf8')
                observations=[]
                for suffix in ('','-restore'):
                    run=subprocess.run([str(args.binary),str(data),'--roster-regular-followups'+suffix],
                                       input=line,text=True,capture_output=True,check=True)
                    observations.append(run.stdout)
                    (folder/(case+suffix+'.host.txt')).write_text(run.stdout,encoding='utf8')
                    (folder/(case+suffix+'.entries.txt')).write_text(run.stderr,encoding='utf8')
                rows=[s.split() for s in observations[0].splitlines() if not s.startswith('CHECKSUM ')]
                expected=[r for r in original['rows'] if r['active']==1]
                differences=[]
                if len(rows)!=len(expected):
                    differences.append(dict(field='row_count',original=len(expected),host=len(rows)))
                for row,reference in zip(rows,expected):
                    if int(row[1])!=reference['tick'] or int(row[2])!=reference['active']:
                        differences.append(dict(field='tick/active',host=row[1:3],original=reference['tick']))
                    actual=dict(zip(FIELDS,map(float,row[3:])))
                    for field in FIELDS:
                        value=reference['bodies'][1][field]
                        # filia-trace uses max_digits10 for a float (nine).
                        if actual[field]!=float(format(value,'.9g')):
                            differences.append(dict(tick=reference['tick'],field=field,
                                                    original=value,host=actual[field]))
                restored=observations[0]==observations[1]
                reached=any(r['bodies'][1]['move']==target for r in expected)
                status='different' if differences or not restored else 'matched' if reached else 'unreached'
                result=dict(id=case,status=status,checked=len(rows),original_target_seen=reached,
                            first=differences[:1],difference_count=len(differences),rollback=not restored,
                            original_final_move=original['rows'][-1]['bodies'][1]['move'])
                results.append(result)
                if status=='matched':verified.append(dict(case=case,checked=len(rows)))
                print(case,status,result['first'],'restore',restored,flush=True)
        report=dict(character=name,suite='regular-followups',
                    context='Two-member team from neutral and real offscreen startup; original regular tag handoff, viewport, category callbacks and body separation. No authored move or successful link is forced.',
                    simulator_sha256=sources[str(args.binary)],sources=sources,results=results,
                    counts={s:sum(r['status']==s for r in results) for s in ('matched','different','unreached')},
                    gameplay_differences=sum(r['status']=='different' for r in results),
                    verified={str(target):verified} if verified else {})
        (folder/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    if any(digest(p)!=h for p,h in sources.items()):raise RuntimeError('Dependencies changed during comparison')


if __name__=='__main__':main()
