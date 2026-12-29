"""Verify live team selector entry paths against original record selections.

These are prepared ready-reserve contexts, including prepared blockstun for
AlphaCounter. They are distinct from the from-neutral combat destination bank.
"""
import argparse,hashlib,json,subprocess
from collections import defaultdict,Counter
from pathlib import Path
import roster_team as team
from roster_inventory import CHARACTERS,ROOT

def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2)+'\n')

def host(binary,data,cases,restore):
    requests=[]
    for c in cases:
        requests.append(' '.join(map(str,[c['id'],c['character'],c['player']-1,int(c['right']),
            int(c['action']=='stunt'),len(c['keys']),*c['keys']]))+'\n')
    result=subprocess.run([binary,data,'--roster-team-destinations'+('-restore' if restore else '')],
        input=''.join(requests),text=True,capture_output=True,check=True,timeout=600)
    actions={};entries=defaultdict(list)
    for line in result.stdout.splitlines():
        ident,tick,action,slot,meter,*rest=line.split()
        actions[ident]=dict(tick=int(tick),action=action,slot=int(slot),meter=float(meter))
    for line in result.stderr.splitlines():
        fields=line.split()
        if fields and fields[0] in ('RESERVE','TEAM_POINT'):
            kind,ident,tick,side,slot,move=fields
            entries[ident].append([int(tick),int(side),int(slot),int(move)])
    return actions,entries

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',type=Path,required=True);p.add_argument('--selectors',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--characters',nargs='+',choices=CHARACTERS)
    a=p.parse_args();binary=a.build/'filia-trace.exe';data=ROOT/'runtime/data02'
    digest=hashlib.sha256(binary.read_bytes()).hexdigest()
    baseline=json.loads((ROOT/'build/destination-implementation/implementation-ledger.json').read_bytes())['destinations']
    summary=[]
    for name in a.characters or CHARACTERS:
        prior=json.loads((a.selectors/(name+'.json')).read_bytes())
        assert prior['counts']=={'matched':64},'Selector comparison did not pass'
        bank=a.selectors/'.reference'/team.runner.key(prior['reference_hashes'])/(prior['reference_key']+'.json')
        original=json.loads(bank.read_bytes())
        assert hashlib.sha256(binary.read_bytes()).hexdigest()==digest
        cases=list(team.selectors(name));actual,entries=host(binary,data,cases,False)
        restored,restored_entries=host(binary,data,list(reversed(cases)),True)
        table=json.loads((ROOT/'build/destination-audit/tables'/f'{name}.json').read_bytes())
        names={m['index']:m['name'] for m in table['moves']}
        targets={r['target'] for r in baseline if r['character']==name and r['status']=='not_yet_verified'}
        results=[];verified=defaultdict(list)
        for c in cases:
            ident=c['id'];selected,=original[ident]['selected'];action=actual[ident]
            side=c['player']-1;slot=0 if c['action']=='tag' else selected['slot']
            observed=[m for t,s,k,m in entries[ident] if t==selected['tick'] and s==side and k==slot]
            expected=selected['path']
            # The native fixture records each dispatched record; collapse
            # repeated records in the same move for comparison with entries.
            path=[]
            for label in expected:
                if not path or path[-1]!=label:path.append(label)
            host_path=[names[m] for m in observed]
            equal=all(action[k]==selected[k] for k in ('tick','action','slot','meter'))
            equal=equal and actual[ident]==restored[ident] and entries[ident]==restored_entries[ident]
            # The selector oracle stops at its first accepted record. The
            # live host also runs the later stage-switch tail in that tick.
            # Compare and credit only the original's measured prefix.
            matched=equal and host_path[:len(path)]==path
            results.append(dict(id=ident,status='matched' if matched else 'different',original=path,host=host_path,
                action=action,entries=entries[ident],restore_equal=entries[ident]==restored_entries[ident]))
            if matched:
                for target in targets.intersection(observed[:len(path)]):
                    verified[target].append(dict(case=ident,tick=selected['tick'],side=side,slot=slot))
        report=dict(character=name,cases=len(cases),counts=dict(Counter(r['status'] for r in results)),
            verified=dict(verified),results=results,simulator_sha256=digest,
            context='prepared ready reserve; prepared blockstun for AlphaCounter',
            original_bank=str(bank),original_sha256=hashlib.sha256(bank.read_bytes()).hexdigest())
        write(a.out/name/'report.json',report);print(name,report['counts'],len(verified),'destinations',flush=True)
        summary.append({k:v for k,v in report.items() if k!='results'})
    write(a.out/'summary.json',dict(characters=summary,cases=sum(r['cases'] for r in summary),
        verified=sum(len(r['verified']) for r in summary)))
    return any(r['counts'].get('different') for r in summary)

if __name__=='__main__':raise SystemExit(main())
