"""Observe original and host DHC entries, then compare leap and super startup.

The reserve is prepared offscreen beside an original-reached Gregor window.
Command selection runs the original record selector, including 0049cdf0.
The existing leap comparison has separately declared viewport inputs; these
are not used by the command selector or credited as camera equivalence.
"""
import argparse,hashlib,json,struct,subprocess,sys
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace
import roster_sequels as sequel
import roster_team as team
from roster_inventory import ROOT,CHARACTERS
from roster_reserve_tools import compare


def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2)+'\n')


def select(oracle,case):
    from unicorn import UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_ECX
    class Selected(Exception):pass
    class Reserve(sequel.Reserve):
        def select(self):
            record=super().select()
            label=self.move['name']
            if label.startswith('DHC') and label[3:].isdigit():raise Selected()
            return record
    table=oracle.table(case['character']);n=oracle.native
    # The original selector can enter Possibly_Called_Kara before the
    # final super chord. Keep every authored intermediate available.
    table.supported=set(range(len(table.moves)))
    origin,_,state=sequel.gregor(oracle,case)
    reserve=Reserve(n,table,case['right'],origin,780,state[0x42])
    reserve.configure(1,False,case['source'],case['player'])
    for i,value in state.items():n.put(reserve.point+4*i,'f',value)
    reserve.set(0x22,state[0x22])
    n.put(reserve.actor+0x2000+0x64,'f',3-case['player'])
    reserve.set(0x87,0);sequel.prepare(oracle,reserve,case)
    if case['rotation']:n.put(reserve.actor+0x343,'b',-1)
    cpu=getattr(n.cpu,'cpu',n.cpu);entries=[];tick=-1
    def entered(cpu,address,size,user):
        if cpu.reg_read(UC_X86_REG_ECX)==reserve.actor:
            definition=struct.unpack('<I',cpu.mem_read(reserve.actor+0x2ec,4))[0]
            entries.append([tick,table.indices[definition]])
    hook=cpu.hook_add(UC_HOOK_CODE,entered,begin=0x49cdf0,end=0x49cdf0)
    try:
        for tick,mask in enumerate(case['keys']):
            reserve.begin();reserve.sample(mask)
            if case['rotation']:sequel.rotate(reserve)
            try:reserve.animate()
            except Selected:return dict(command=reserve.current,tick=tick,entries=entries)
        return dict(command=None,tick=tick,entries=entries)
    finally:cpu.hook_del(hook)


def worker(task):
    name,opt=task
    sys.path.insert(0,str(ROOT/'output/native-compare-deps'))
    from filia_reference import UnsupportedTransition
    from roster_reference import RosterReference
    from unicorn.x86_const import UC_X86_REG_EIP
    build=Path(opt['build']);binary=build/'filia-trace.exe';dump=build/'skullgirls-foit-dump.exe'
    data=ROOT/'runtime/data02';exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe'
    modules=ROOT/'output/native-compare-deps';out=Path(opt['out'])/name
    digest=hashlib.sha256(binary.read_bytes()).hexdigest()
    cases=list(sequel.cases(binary,data,name,prepared=True,spaced_commands=opt.get('spaced_commands',False)))
    captured=defaultdict(list)
    def command(binary,data,mode,requests):
        mode=mode.replace('--roster-sequels','--roster-sequel-destinations')
        result=subprocess.run([binary,data,mode],input='\n'.join(requests)+'\n',
            text=True,capture_output=True,check=True,timeout=600)
        for line in result.stderr.splitlines():
            kind,ident,tick,side,move=line.split();assert kind=='DHCENTRY'
            captured[ident].append([int(tick),int(move)])
        return result.stdout.splitlines()
    sequel.command=command
    actual=sequel.host(binary,data,cases);entries=dict(captured);captured.clear()
    restored=sequel.host(binary,data,list(reversed(cases)),True);reverse_entries=dict(captured)
    sources=team.hashes(SimpleNamespace(exe=exe,data=data,modules=modules,fast=False),dump)
    for filename in ('verify-roster-sequel-destinations','roster_sequels','original_sequels',
                     'roster_reserve_tools','roster_scenarios','roster_inventory','roster_categories',
                     'roster_spawn_scene','roster_animation_flags','roster_entities'):
        sources[filename]=hashlib.sha256((ROOT/'scripts'/f'{filename}.py').read_bytes()).hexdigest()
    bank=Path(opt['out'])/'.reference'/team.runner.key(sources)
    # The old isolated selector assumed assist availability was always 1.
    # Publish 22 through the original stage function for the actual Gregor
    # record; otherwise a kara assist incorrectly masks a valid DHC chord.
    old_gregor=sequel.gregor;availability={}
    def gregor(oracle,case):
        key=(case['player'],case['right'],tuple(case['keys'][:-1]));actors=[]
        scene=oracle.collision;ordinary=scene.participants
        def participants(*args,**kwargs):
            pair=ordinary(*args,**kwargs);actors[:]=pair;return pair
        scene.participants=participants
        try:origin,tick,state=old_gregor(oracle,case)
        finally:scene.participants=ordinary
        if key not in availability:
            from unicorn.x86_const import UC_X86_REG_EBP,UC_X86_REG_EDI,UC_X86_REG_ECX
            point=actors[case['player']-1];n=oracle.native;cpu=n.cpu;stack=n.stack
            definition=point.tables.definitions[point.current]
            n.put(definition+0x14,'B',point.move['type'])
            n.put(stack-0x120,'I',point.actor);n.put(stack-0x124,'I',3*(case['player']-1))
            n.put(stack-0x134,'I',0)
            cpu.reg_write(UC_X86_REG_EBP,stack);cpu.reg_write(UC_X86_REG_EDI,point.viewport.base)
            n.run(0x58d05a,0x58d0cb)
            value=cpu.reg_read(UC_X86_REG_ECX)
            availability[key]=value if value<0x80000000 else value-0x100000000
        return origin,tick,dict(state,**{})|{0x22:availability[key]}
    sequel.gregor=gregor
    oracle=None;results=[];verified=defaultdict(list)
    for case in cases:
        path=bank/(team.runner.key(case)+'.json')
        if path.exists():original=json.loads(path.read_bytes())
        else:
            if oracle is None:
                oracle=RosterReference(exe,dump,data,modules);oracle.native.set_floor(64)
                def run(start,end):
                    cpu=oracle.native.cpu;cpu.emu_start(start,end,count=2000000)
                    if cpu.reg_read(UC_X86_REG_EIP)!=end:raise RuntimeError(f'Original routine at {start:#x} did not return')
                oracle.native.run=run
            original=dict(frames=[])
            try:
                original['selection']=select(oracle,case)
                sequel.measure(oracle,case,original)
            except UnsupportedTransition as error:original['reason']=str(error)
            write(path,original)
        ident=case['id'];result=compare(case,original,actual[ident],restored[ident])
        selection=original.get('selection',{});target=selection.get('command')
        original_ticks=[t for t,m in selection.get('entries',[]) if m==target]
        host_ticks=[t for t,m in entries.get(ident,[]) if m==target]
        result.update(host_entries=entries.get(ident,[]),entry_restore_equal=entries.get(ident,[])==reverse_entries.get(ident,[]),
                      reference=str(path.relative_to(ROOT)))
        result['entry_equal']=bool(original_ticks) and original_ticks==host_ticks
        if (result['status']=='matched' and not case['negative'] and result['entry_equal'] and
            result['entry_restore_equal'] and target==case['target'] and selection['tick']==len(case['keys'])-1):
            verified[target].append(dict(case=ident,ticks=original_ticks))
        results.append(result)
    assert digest==hashlib.sha256(binary.read_bytes()).hexdigest(),'Host changed during verification'
    report=dict(character=name,context='prepared offscreen reserve; original Gregor window; separate leap/startup checks',
        cases=len(cases),counts=dict(Counter(r['status'] for r in results)),verified=dict(verified),results=results,
        simulator_sha256=digest,reference_hashes=sources)
    write(out/'report.json',report);write(out/'cases.json',cases)
    print(name,report['counts'],len(verified),'destinations',flush=True)
    return {k:v for k,v in report.items() if k not in ('results','reference_hashes')}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--characters',nargs='+',choices=CHARACTERS);p.add_argument('--workers',type=int,default=2)
    p.add_argument('--spaced-commands',action='store_true',help='Avoid overlapping four-frame kara-assist chords in long supers')
    a=p.parse_args();opt=dict(build=str(a.build.resolve()),out=str(a.out.resolve()),spaced_commands=a.spaced_commands)
    with ProcessPoolExecutor(a.workers,max_tasks_per_child=1) as pool:
        rows=list(pool.map(worker,[(name,opt) for name in (a.characters or CHARACTERS)]))
    write(a.out/'summary.json',dict(characters=rows,cases=sum(r['cases'] for r in rows),verified=sum(len(r['verified']) for r in rows)))


if __name__=='__main__':main()
