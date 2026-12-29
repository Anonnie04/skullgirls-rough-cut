"""Observe real move-entry calls while replaying legal inputs in both engines.

The x86 hook observes FUN_0049cdf0 without changing its code or state. A
destination passes only with matching entry ticks, the complete existing
gameplay comparison, and a restored replay. This is bounded destination
coverage, not proof of every incoming link or full-character acceptance.
"""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import hashlib
import importlib
import json
from pathlib import Path
import struct
import subprocess
import time
import zlib


def digest(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def run(task):
    name, options = task
    from filia_reference import UnsupportedTransition
    import roster_native
    roster_native.install()
    runner=importlib.import_module('compare-roster')
    root=Path(options['root']);out=Path(options['out'])/name;out.mkdir(parents=True,exist_ok=True)
    residual=[r for r in json.loads((root/'build/destination-audit/explained/destinations.json').read_bytes()) if r['character']==name]
    cases={c['id']:c for c in map(json.loads,(root/'build/roster-full64'/name/'inputs.jsonl').read_text().splitlines())}
    selected={};targets={}
    for row in residual:
        choices=[cases[i] for i in row['original_positive_target_trials'] if i in cases and cases[i]['intent']!='reject']
        for player in (1,2):
            for right in (False,True):
                available=[c for c in choices if c['player']==player and c['facing_right']==right]
                if not available:continue
                case=min(available,key=lambda c:(c['opponent']!='filia',len(c['frames']),c['id']))
                selected[case['id']]=case;targets.setdefault(case['id'],[]).append(row['target'])
    chosen=list(selected.values())
    (out/'inputs.jsonl').write_text(''.join(json.dumps(c,separators=(',',':'))+'\n' for c in chosen))
    if not chosen:return dict(character=name,cases=0,verified=[])
    binary=root/'build/roster-current-release/filia-trace.exe';data=root/'runtime/data02'
    hosts=[];entries=[]
    for restore in (() if options['native_only'] else (False,True)):
        ordered=list(reversed(chosen)) if restore else chosen
        process=subprocess.run([binary,data,'--roster-destinations'+('-restore' if restore else '')],
                               input=''.join(runner.serialize(ordered)).encode(),capture_output=True,timeout=600,check=True)
        hosts.append(runner.filia.parse(process.stdout,ordered));index=defaultdict(list)
        for line in process.stderr.decode().splitlines():
            kind,key,tick,side,move=line.split()
            if kind!='ENTRY':raise ValueError(line)
            index[key].append((int(tick),int(side),int(move)))
        entries.append(index)
        (out/('restored-entries.json' if restore else 'host-entries.json')).write_text(json.dumps(index))
    runner.init_oracle(root.parent/'steamapps/common/Skullgirls/SkullGirls.exe',root/'build/roster-c64-firstpass/skullgirls-foit-dump.exe',data,root/'output/native-compare-deps',True)
    oracle=runner.oracle
    from unicorn import UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_ECX
    native=oracle.native;cpu=native.cpu.cpu
    points={};events=[];tick=-1
    participants=oracle.collision.participants
    def observe_participants(*args,**kwargs):
        points.clear();pair=participants(*args,**kwargs)
        points.update({point.actor:(side,point.tables) for side,point in enumerate(pair)})
        return pair
    oracle.collision.participants=observe_participants
    def observe_entry(cpu,address,size,user):
        actor=cpu.reg_read(UC_X86_REG_ECX)
        if tick<0 or actor not in points:return
        side,table=points[actor]
        definition=struct.unpack('<I',cpu.mem_read(actor+0x2ec,4))[0]
        events.append((tick,side,table.indices[definition]))
    hook=cpu.hook_add(UC_HOOK_CODE,observe_entry,begin=0x49cdf0,end=0x49cdf0)
    sources={str(p.relative_to(root)):digest(p) for p in (root/'scripts').glob('*.py')}
    for p in (root.parent/'steamapps/common/Skullgirls/SkullGirls.exe',data/'characters-foits.gfs',root/'build/roster-c64-firstpass/skullgirls-foit-dump.exe'):
        sources[str(p)]=digest(p)
    (out/'native-sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    cache=out/'native-cache';cache.mkdir(exist_ok=True)
    results=[];native_entries={};verified=defaultdict(list)
    for case in chosen:
        frames=[];events=[];tick=-1;reason=None
        saved=cache/(runner.key(dict(case=case,sources=sources))+'.z')
        if saved.exists():
            frames,reason,events=json.loads(zlib.decompress(saved.read_bytes()))
        else:
            try:
                stream=iter(oracle.run_case(case))
                for tick in range(len(case['frames'])):frames.append(next(stream))
            except UnsupportedTransition as error:reason=str(error)
            except Exception as error:reason=type(error).__name__+': '+str(error)
            saved.write_bytes(zlib.compress(json.dumps([frames,reason,events],separators=(',',':')).encode()))
        native_entries[case['id']]=events
        if options['native_only']:
            results.append(dict(id=case['id'],frames=len(frames),reason=reason,entries=len(events)))
            continue
        result=runner.compare(case,hosts[0][case['id']],hosts[1][case['id']],frames,reason)
        result['entries_restore_equal']=entries[0][case['id']]==entries[1][case['id']]
        result['destinations']=[]
        for target in targets[case['id']]:
            side=case['player']-1
            original=[t for t,s,m in events if s==side and m==target]
            host=[t for t,s,m in entries[0][case['id']] if s==side and m==target]
            accepted=bool(original and original==host and result['status']=='matched' and not reason and not result.get('first') and not result.get('rollback') and result['entries_restore_equal'])
            result['destinations'].append(dict(target=target,original=original,host=host,verified=accepted))
            if accepted:verified[target].append(case['id'])
        results.append(result)
    cpu.hook_del(hook)
    (out/'native-entries.json').write_text(json.dumps(native_entries))
    report=dict(character=name,cases=len(chosen),verified=dict(verified),results=results,
                simulator_sha256=digest(binary),inputs_sha256=digest(out/'inputs.jsonl'))
    (out/('native-report.json' if options['native_only'] else 'report.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(name,len(verified),'destinations verified;',len(chosen),'cases',flush=True)
    return {k:v for k,v in report.items() if k!='results'}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--characters',nargs='+');p.add_argument('--workers',type=int,default=4)
    p.add_argument('--native-only',action='store_true')
    a=p.parse_args();from roster_inventory import CHARACTERS
    root=Path(__file__).resolve().parent.parent;out=a.out.resolve();out.mkdir(parents=True,exist_ok=True)
    options=dict(root=str(root),out=str(out),native_only=a.native_only);tasks=[(name,options) for name in (a.characters or CHARACTERS)]
    with ProcessPoolExecutor(max_workers=a.workers) as pool:rows=list(pool.map(run,tasks))
    report=dict(scope='Bounded legal-input destination entry and complete gameplay/restore comparison',
                cases=sum(r['cases'] for r in rows),verified=sum(len(r['verified']) for r in rows),characters=rows)
    (out/('native-summary.json' if a.native_only else 'summary.json')).write_text(json.dumps(report,indent=2)+'\n');print(report['verified'],'verified destinations',flush=True)


if __name__=='__main__':main()
