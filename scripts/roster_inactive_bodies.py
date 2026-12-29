"""Compare explicitly prepared inactive move bodies, without reachability credit.

The source move is injected into both engines. Original 0049CDF0 performs its
entry reset; subsequent instructions, child clocks, physics, and rollback run
normally. These results must remain separate from legal input-path evidence.
"""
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
from roster_inventory import ROOT


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--targets',nargs='+',type=int)
    args=parser.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    roster_native.install();runner=importlib.import_module('compare-roster')
    exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe'
    oracle=FastRosterReference(exe,ROOT/'build/roster-c64-firstpass/skullgirls-foit-dump.exe',
                              ROOT/'runtime/data02',ROOT/'output/native-compare-deps')
    entry=EntryReference(oracle)
    runner.configure(oracle);runner.extensions.configure(oracle);runner.spawns.configure(oracle)
    import roster_spawn_scene
    roster_spawn_scene.ROOTS['painwheel']=tuple(dict.fromkeys((*roster_spawn_scene.ROOTS['painwheel'],27)))
    adapters=list(runner.SCENE_FIXES)
    adapters.extend(importlib.import_module(n) for n in ('roster_child_lifetime','roster_resource_children',
        'roster_destination_capture_context','roster_capture_release','roster_destination_helpers',
        'roster_point_tears','roster_followup_context'))
    for adapter in adapters:adapter.configure(oracle)
    from unicorn.x86_const import UC_X86_REG_ECX,UC_X86_REG_ESP
    create=oracle.collision.participants
    selected={}
    script_observations=[]
    def participants(*a,**kw):
        points=create(*a,**kw);point=points[0];n=point.native
        source=selected['source'];height=selected['height']
        if source==535:
            point.tables.supported=set(point.tables.supported)|{m['index'] for m in point.tables.moves
                if m['name'].startswith('DHC')}
        point.current=source;point.move=point.tables.moves[source]
        n.put(point.actor+0x2ec,'I',point.tables.prepare(source))
        n.put(n.stack,'II',n.stop,0)
        n.cpu.reg_write(UC_X86_REG_ECX,point.actor)
        n.cpu.reg_write(UC_X86_REG_ESP,n.stack)
        n.run(0x49cdf0,n.stop)
        # 0049CDF0 initializes record zero for its caller's immediate
        # record evaluator. Our first scheduled select() advances a clock,
        # so prepare the pre-record-zero cursor rather than skip record 0.
        n.put(point.actor+0x3a4,'ii',-1,0)
        point.y=height;point.support=int(not height)
        point.set(0x9e,0);point.set(0x9f,0)
        point.set(0xa1,height+n.floor)
        apply=point.apply_frame
        def frame(part,*,variant=False):
            watch=any(e[4]==[17,52] for v in part.get('variants',[]) for e in v['script'])
            if watch:
                other=points[1]
                script_observations.append(dict(tick=entry.tick,move=point.current,
                    flash_kind=point.slot(0x86),opponent_capture=other.slot(9),
                    opponent_captured=other.slot(10),before_stop=other.slot(52)))
            result=apply(part,variant=variant)
            if watch:script_observations[-1]['after_stop']=points[1].slot(52)
            return result
        point.apply_frame=frame
        record=point.apply_record
        def record_step(index):
            watch=entry.tick==0
            before=[point.slot(0x47),point.slot(0x86)] if watch else None
            result=record(index)
            if watch:script_observations.append(dict(tick=entry.tick,record=index,
                move=point.current,flash_before=before,flash_after=[point.slot(0x47),point.slot(0x86)]))
            return result
        point.apply_record=record_step
        return points
    oracle.collision.participants=participants
    dependencies=[exe,args.binary,Path(__file__),Path(runner.__file__),Path(roster_native.__file__),
                  *(Path(a.__file__) for a in adapters)]
    sources={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in dependencies}
    audit=json.loads((ROOT/'build/destination-completion/original-producer-audit.json').read_bytes())
    results=[]
    for group in audit['records']:
        name=group['character']
        for source in group['targets']:
            if args.targets and source not in args.targets:continue
            label=oracle.table(name).moves[source]['name']
            height=300 if label.startswith(('DoubleJump','j.')) else 0
            selected.update(source=source,height=height)
            for right in (False,True):
                case=dict(id=f'{name}.prepared-body.{source}.{int(right)}',character=name,
                          opponent='filia',player=1,facing_right=right,gap=1300,meter=[500,500],
                          expected_move=source,primary_target=source,category='prepared-inactive-body',
                          intent='explicit diagnostic entry, not reachability',frames=[[0,0] for _ in range(180)])
                script_observations.clear()
                rows,reason,native_entries=entry.run(case)
                (args.out/(case['id']+'.native.json')).write_text(json.dumps(dict(case=case,rows=rows,reason=reason,entries=native_entries)),encoding='utf8')
                tokens=''.join(runner.serialize([case])).split();tokens.insert(8,f'P{source}:{height}')
                line=' '.join(tokens)+'\n';hosts=[];events=[]
                for suffix in ('','-restore'):
                    result=subprocess.run([str(args.binary),str(ROOT/'runtime/data02'),'--roster-destinations'+suffix],
                                          input=line.encode(),capture_output=True,check=True)
                    (args.out/(case['id']+suffix+'.host.txt')).write_bytes(result.stdout)
                    (args.out/(case['id']+suffix+'.entries.txt')).write_bytes(result.stderr)
                    hosts.append(runner.filia.parse(result.stdout,[case])[case['id']])
                    events.append(result.stderr)
                result=runner.compare(case,hosts[0],hosts[1],rows,reason)
                result.update(character=name,target=source,name=label,prepared_height=height,
                              entry_restore_equal=events[0]==events[1],legal_entry_verified=False,
                              original_stop_writes=deepcopy(script_observations))
                result['body_matches']=bool(not reason and len(rows)==len(case['frames']) and
                    not result.get('first') and not result.get('rollback') and result['entry_restore_equal'])
                results.append(result)
                (args.out/'report.json').write_text(json.dumps(dict(scope=__doc__,sources=sources,
                    results=results,verified={}),indent=2)+'\n',encoding='utf8')
                print(case['id'],result['status'],'body',result['body_matches'],'first',result.get('first',{}).get('tick'),'reason',reason,flush=True)
    if any(hashlib.sha256(Path(p).read_bytes()).hexdigest()!=h for p,h in sources.items()):
        raise RuntimeError('Dependency changed during comparison')


if __name__=='__main__':main()
