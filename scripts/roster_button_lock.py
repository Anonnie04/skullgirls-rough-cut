"""Compare the original stage button-lock exception after real head-detach inputs."""
import argparse
from copy import deepcopy
import hashlib
import importlib
import json
from pathlib import Path
import subprocess

import roster_native
from roster_fast import FastRosterReference
from roster_entry_reference import EntryReference
from original_camera import OriginalCamera
from roster_inventory import ROOT


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    roster_native.install();runner=importlib.import_module('compare-roster')
    exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe'
    oracle=FastRosterReference(exe,ROOT/'build/roster-c64-firstpass/skullgirls-foit-dump.exe',
                              ROOT/'runtime/data02',ROOT/'output/native-compare-deps')
    entry=EntryReference(oracle)
    runner.configure(oracle);runner.extensions.configure(oracle);runner.spawns.configure(oracle)
    adapters=list(runner.SCENE_FIXES)
    adapters.extend(importlib.import_module(n) for n in ('roster_child_lifetime','roster_resource_children',
        'roster_destination_capture_context','roster_capture_release','roster_destination_helpers'))
    for adapter in adapters:adapter.configure(oracle)
    base=next(json.loads(l) for l in (ROOT/'build/destination-completion/foundation-branch-inputs/msfortune/inputs.jsonl').read_text().splitlines()
              if json.loads(l)['id']=='msfortune.foundation-branch.159.0')
    dependencies=[exe,args.binary,Path(__file__),Path(runner.__file__),Path(roster_native.__file__),
                  *(Path(a.__file__) for a in adapters)]
    sources={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in dependencies}
    results=[];verified=[]
    for right in (False,True):
        for locked in (False,True):
            case=deepcopy(base);case['id']=f'msfortune.button-lock.{int(right)}.{int(locked)}'
            case['facing_right']=right;case['expected_move']=case['primary_target']=159 if locked else 157
            if not right:
                case['frames']=[[(k&~3)|((k&1)<<1)|((k&2)>>1) for k in pair] for pair in case['frames']]
            oracle.native.put(0xc5f01c,'I',OriginalCamera.hash('OKWithButtonsLocked'))
            entry.events=[];entry.tick=-1;rows=[]
            stream=iter(oracle.run_case(case))
            for tick in range(len(case['frames'])):
                entry.tick=tick;oracle.native.put(0xc5d9ad,'B',int(locked and tick>=70))
                rows.append(next(stream))
            original_entries=deepcopy(entry.events)
            (args.out/(case['id']+'.native.json')).write_text(json.dumps(dict(case=case,rows=rows,entries=original_entries)),encoding='utf8')
            tokens=''.join(runner.serialize([case])).split()
            if locked:tokens.insert(8,'L70')
            line=' '.join(tokens)+'\n';hosts=[];events=[]
            for suffix in ('','-restore'):
                result=subprocess.run([str(args.binary),str(ROOT/'runtime/data02'),'--roster-destinations'+suffix],
                                      input=line.encode(),capture_output=True,check=True)
                (args.out/(case['id']+suffix+'.host.txt')).write_bytes(result.stdout)
                (args.out/(case['id']+suffix+'.entries.txt')).write_bytes(result.stderr)
                hosts.append(runner.filia.parse(result.stdout,[case])[case['id']])
                events.append([[int(t),int(s),int(m)] for _,_,t,s,m in (l.split() for l in result.stderr.decode().splitlines())])
            report=runner.compare(case,hosts[0],hosts[1],rows,None)
            times=lambda ev:[t for t,s,m in ev if s==0 and m==case['primary_target'] and t>=70]
            matches=times(events[0])==times(original_entries) and bool(times(original_entries))
            report.update(stage_lock_at=70 if locked else None,entry_matches=matches,
                          entry_restore_equal=events[0]==events[1],original_entry_ticks=times(original_entries))
            if not report.get('first') and not report.get('rollback') and matches and report['entry_restore_equal']:
                report['visible_intent_status']=report['status'];report['status']='matched'
                if locked:verified.append(dict(case=case['id'],side=0,ticks=times(original_entries),checked=len(rows)))
            results.append(report)
            print(case['id'],report['status'],'entry',times(original_entries),'first',report.get('first',{}).get('tick'),flush=True)
    if any(hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h for p,h in sources.items()):
        raise RuntimeError('Dependency changed during comparison')
    report=dict(character='msfortune',suite='stage-button-lock',
        context='Head detach and recall commands start from neutral. Original DAT_00C5D9AD is prepared at tick70 to represent the between-downs stage lock; no actor move, flag, head or successful input is forced. Unlocked controls use the same inputs.',
        simulator_sha256=sources[str(args.binary)],sources=sources,results=results,
        gameplay_differences=sum(r['status']=='different' for r in results),
        verified={'159':verified} if verified else {})
    (args.out/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':main()
