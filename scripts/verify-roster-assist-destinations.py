"""Verify residual named-assist destinations through complete grounded actions.

Both engines receive the existing prepared grounded-reserve context. Actual
0049cdf0 entries and host entries are observed without selecting a target in
the test harness; the configured assist name chooses the action independently.
"""
import argparse,hashlib,json,struct,subprocess,sys
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
import roster_reserve as reserve
import roster_team as team
from roster_inventory import ROOT,CHARACTERS
from roster_reserve_tools import compare


def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2)+'\n')


def host(binary,data,cases,restore):
    lines=[' '.join(map(str,[c['id'],c['character'],c['opponent'],c['player']-1,int(c['right']),
                            json.dumps(c['name']),c['gap'],c['behind']])) for c in cases]
    result=subprocess.run([binary,data,'--roster-assist-destinations'+('-restore' if restore else '')],
        input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True,timeout=600)
    frames={c['id']:[] for c in cases};entries=defaultdict(list)
    for line in result.stdout.splitlines():
        ident,*values=line.split()
        if values[0]=='failed':frames[ident]=' '.join(values[1:]);continue
        assert int(values[0])==len(frames[ident])
        frames[ident].append(dict(zip(reserve.FIELDS['named'],map(float,values),strict=True)))
    for line in result.stderr.splitlines():
        kind,ident,tick,side,slot,move=line.split();assert kind=='ASSIST' and int(slot)==1
        entries[ident].append([int(tick),int(move)])
    return frames,entries


def worker(task):
    name,opt=task
    sys.path.insert(0,str(ROOT/'output/native-compare-deps'))
    from filia_reference import UnsupportedTransition
    from roster_fast import FastRosterReference
    from roster_reference import RosterReference
    from unicorn import UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_ECX
    build=Path(opt['build']);binary=build/'filia-trace.exe';dump=build/'skullgirls-foit-dump.exe'
    data=ROOT/'runtime/data02';exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe'
    modules=ROOT/'output/native-compare-deps';out=Path(opt['out'])/name
    baseline=json.loads((ROOT/'build/destination-implementation/implementation-ledger.json').read_bytes())['destinations']
    targets={r['target'] for r in baseline if r['character']==name and r['status']=='not_yet_verified'
             and (r['target'] in opt['targets'] if opt.get('targets') else r['route']=='assist-dispatch')}
    actions=set(opt.get('actions') or targets)
    cases=[c for c in reserve.cases(binary,data,name) if c['probe']=='named' and c['target'] in actions]
    if opt.get('gaps'):
        cases=[dict(c,id=c['id']+f'.gap-{gap}',gap=gap) for c in cases for gap in opt['gaps']]
    if opt.get('child_clocks'):
        for case in cases:case['full_child_clocks']=True
    digest=hashlib.sha256(binary.read_bytes()).hexdigest()
    actual,entries=host(binary,data,cases,False)
    restored,restored_entries=host(binary,data,list(reversed(cases)),True)
    args=SimpleNamespace(exe=exe,data=data,modules=modules,fast=True)
    sources=team.hashes(args,dump)
    for filename in ('verify-roster-assist-destinations','roster_reserve','roster_reserve_tools','filia_named_assists',
                     'roster_named_assists','roster_anchors','roster_categories','roster_inventory','roster_contacts',
                     'roster_predicates','roster_spawn_scene','roster_animation_flags','roster_entities'):
        sources[filename]=hashlib.sha256((ROOT/'scripts'/f'{filename}.py').read_bytes()).hexdigest()
    if opt.get('extended_original'):
        import roster_reserve_followup as followup
        import roster_reserve_recovery as recovery
        for filename in ('roster_reserve_followup','roster_reserve_recovery','roster_reserve_camera',
                         'roster_reserve_order',*recovery.SOURCES,*recovery.EXTRA):
            sources[filename]=hashlib.sha256((ROOT/'scripts'/f'{filename}.py').read_bytes()).hexdigest()
        sources['extended-original-actions']='native-viewport-and-anchor-v1'
    bank=Path(opt['out'])/'.reference'/team.runner.key(sources)
    active={};grounded=reserve.grounded
    def prepare(oracle,case):
        point,source=grounded(oracle,case)
        active['point']=point
        return point,source
    reserve.grounded=prepare
    def reference(fast=True):
        oracle=(FastRosterReference if fast else RosterReference)(exe,dump,data,modules)
        oracle.native.set_floor(64)
        cpu=getattr(oracle.native.cpu,'cpu',oracle.native.cpu)
        def entered(cpu,address,size,user):
            point=active.get('point')
            if point is None or cpu.reg_read(UC_X86_REG_ECX)!=point.actor:return
            definition=struct.unpack('<I',cpu.mem_read(point.actor+0x2ec,4))[0]
            active['entries'].append([len(active['result']['frames']),point.tables.indices[definition]])
        cpu.hook_add(UC_HOOK_CODE,entered,begin=0x49cdf0,end=0x49cdf0)
        return oracle
    oracle=None;results=[];verified=defaultdict(list)
    for case in cases:
        path=bank/(team.runner.key(case)+'.json')
        if path.exists():original=json.loads(path.read_bytes())
        else:
            if oracle is None:oracle=reference()
            for attempt in range(2):
                active.clear();original=dict(frames=[],entries=[])
                active.update(result=original,entries=original['entries'])
                try:
                    if opt.get('extended_original') and name=='eliza' and case['target']==188:
                        followup.anchor(oracle,case,original)
                    elif opt.get('extended_original') and (name=='painwheel' or (name=='cerebella' and case['target']==200)):
                        recovery._run(oracle,case,original)
                    else:
                        reserve.measure(oracle,case,original)
                    break
                except UnsupportedTransition as error:
                    original['reason']=str(error);break
                except OSError:
                    if attempt:raise
                    oracle=reference(False)
            write(path,original)
        ident=case['id'];observed=dict(original)
        result=compare(case,observed,actual[ident],restored[ident])
        result['entry_restore_equal']=entries[ident]==restored_entries[ident]
        result['original_entries']=original['entries'];result['host_entries']=entries[ident]
        result['reference']=str(path.relative_to(ROOT))
        if result['status']=='matched' and result['entry_restore_equal']:
            for target in targets:
                native=[t for t,m in original['entries'] if m==target]
                host_ticks=[t for t,m in entries[ident] if m==target]
                if native and native==host_ticks:
                    verified[target].append(dict(case=ident,ticks=native))
        results.append(result)
    assert digest==hashlib.sha256(binary.read_bytes()).hexdigest(),'Host changed during verification'
    report=dict(character=name,context='prepared grounded reserve; complete selected action',
                cases=len(cases),counts=dict(Counter(r['status'] for r in results)),verified=dict(verified),
                results=results,simulator_sha256=digest,reference_hashes=sources)
    write(out/'report.json',report);write(out/'cases.json',cases)
    print(name,report['counts'],len(verified),'destinations',flush=True)
    return {k:v for k,v in report.items() if k not in ('results','reference_hashes')}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--characters',nargs='+',choices=CHARACTERS);p.add_argument('--workers',type=int,default=2)
    p.add_argument('--child-clocks',action='store_true',help='Execute original named-assist child timelines and parent writes')
    p.add_argument('--extended-original',action='store_true',help='Use existing original viewport/anchor action probes')
    p.add_argument('--targets',nargs='+',type=int,help='Observe these residual destinations, including assist-only follow-ups')
    p.add_argument('--actions',nargs='+',type=int,help='Named-assist entry actions used to reach the observed follow-ups')
    p.add_argument('--gaps',nargs='+',type=int,help='Initial opponent separations for the complete named action')
    a=p.parse_args();opt=dict(build=str(a.build.resolve()),out=str(a.out.resolve()),child_clocks=a.child_clocks,
                            extended_original=a.extended_original,targets=a.targets,actions=a.actions,gaps=a.gaps)
    with ProcessPoolExecutor(a.workers,max_tasks_per_child=1) as pool:
        rows=list(pool.map(worker,[(name,opt) for name in (a.characters or CHARACTERS)]))
    write(a.out/'summary.json',dict(characters=rows,cases=sum(r['cases'] for r in rows),verified=sum(len(r['verified']) for r in rows)))


if __name__=='__main__':main()
