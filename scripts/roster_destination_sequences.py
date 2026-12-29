"""Search original-reached input prefixes for remaining authored follow-ups.

Every trial starts from neutral. Only controller masks change: no source move,
resource, contact flag, recovery opportunity, or requested destination is seeded.
Successful original entries become saved inputs for the ordinary host replay.
"""
import argparse,hashlib,importlib,json,sys,zlib
from collections import defaultdict,Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from itertools import combinations,product
from types import SimpleNamespace
from roster_inventory import CHARACTERS
from roster_scenarios import _stream,_visible
from filia_inventory import _reads_input,mirror
from roster_entry_reference import EntryReference

ROOT=Path(__file__).resolve().parents[1]

def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')


def command_variants(condition):
    original=_stream(condition)
    variants=[original]
    # Aggregate punch/kick edges count newly pressed physical buttons.
    # After LP startup, LP+MP has only one new edge; MP+HP can take the
    # original two-punch lenient-dash link on that same startup tick.
    if original and condition['steps'] and not condition['steps'][0]['invert']:
        buttons=condition['steps'][0]['buttons']
        for index in range(6,12):
            if buttons[index] not in (0,2):continue
            base=16 if index%2 else 128
            count=(index-6)//2+1
            for chosen in combinations((base,base*2,base*4),count):
                variant=original[:-1]+[(original[-1]&~(base*7))|sum(chosen)]
                if variant not in variants:variants.append(variant)
    return variants

def search(task):
    name,opt=task
    import roster_native
    roster_native.install();r=importlib.import_module('compare-roster')
    table=json.loads((ROOT/'build/destination-audit/tables'/f'{name}.json').read_bytes())
    rows=json.loads((ROOT/'build/destination-implementation/implementation-ledger.json').read_bytes())['destinations']
    targets={x['target'] for x in rows if x['character']==name and x['status']=='not_yet_verified'
             and x['route'] not in ('team','intro','assist-dispatch','recovery-or-burst','normal-dispatch')}
    if opt.get('remaining_ledger'):
        remaining=json.loads(Path(opt['remaining_ledger']).read_bytes())['destinations']
        targets.intersection_update(x['target'] for x in remaining
            if x['character']==name and x['disposition']=='unverified')
    if opt['targets']:targets.intersection_update(opt['targets'])
    if opt.get('names'):targets={t for t in targets if table['moves'][t]['name'] in opt['names']}
    for folder in opt.get('verified_roots',[]):
        path=Path(folder)/name/'report.json'
        if path.exists():targets.difference_update(map(int,json.loads(path.read_bytes())['verified']))
    incoming=defaultdict(list)
    for move in table['moves']:
        for ordinal,link in enumerate(move['transitions']):
            if link['target'] in targets and _reads_input(link['condition']):
                incoming[link['target']].append((move['index'],ordinal,link['condition']))
    sources={source for links in incoming.values() for source,_,_ in links}
    base=ROOT/'build/roster-full64'/name
    cases=list(map(json.loads,(base/'inputs.jsonl').read_bytes().splitlines()))
    old=json.loads((base/'report.json').read_bytes())['results']
    candidates=defaultdict(list)
    def collect(case,frames,reason,entries=()):
        if reason:return
        # Opposing mirror actors provide earned guard and hurt sources.
        for side in ((0,1) if case['opponent']==name else (case['player']-1,)):
            prefix='p2_' if side else ''
            seen=set()
            for frame in frames:
                source=frame[prefix+'move'];tick=frame['tick']
                contacts=(frame.get(prefix+'hits',0),frame.get(prefix+'blocked',0))
                signature=(source,frame[prefix+'record'],contacts)
                if source not in sources or signature in seen or frame[prefix+'stop']:continue
                seen.add(signature)
                candidates[source].append((case,tick,side,frame[prefix+'facing'],any(contacts),False))
            if opt.get('entry_prefixes'):
                # Immediate dispatchers have no post-tick frame. Supply
                # controller input before their observed entry; the native
                # selector must still earn the entire path from neutral.
                for tick,recipient,source in entries:
                    if recipient!=side or source not in sources or tick<=0:continue
                    frame=frames[tick-1]
                    if frame[prefix+'stop']:continue
                    candidates[source].append((case,tick-1,side,frame[prefix+'facing'],
                        bool(frame.get(prefix+'hits',0) or frame.get(prefix+'blocked',0)),True))
    for case,prior in ([] if opt.get('prefix_only') else zip(cases,old,strict=True)):
        if case['player']!=1 or not case['facing_right'] or case['intent']=='reject':continue
        bank=ROOT/'build/.roster-reference'/prior['reference_bank']/(r.key(case)+'.z')
        collect(case,*r.read_trace(bank))
    # Each additional prefix was itself reached from neutral by original
    # execution. Reusing it explores the stateful follow-up graph without
    # injecting a stance, resource, move, or opportunity into either engine.
    for folder in opt.get('prefix_results',[]):
        source=Path(folder)/name
        if not (source/'report.json').exists():continue
        reports={v['id']:v for v in json.loads((source/'report.json').read_bytes())['results']}
        for line in (source/'inputs.jsonl').read_bytes().splitlines():
            case=json.loads(line);prior=reports[case['id']]
            frames,reason,entries=json.loads(zlib.decompress((ROOT/prior['reference']).read_bytes()))
            collect(case,frames,reason,entries)
    exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe';dump=ROOT/'build/roster-c64-firstpass/skullgirls-foit-dump.exe'
    data=ROOT/'runtime/data02';modules=ROOT/'output/native-compare-deps'
    deps=r.dependencies(SimpleNamespace(exe=exe,data=data,modules=modules,fast=True),dump,name)
    deps['entry-observer']=hashlib.sha256((ROOT/'scripts/roster_entry_reference.py').read_bytes()).hexdigest()
    extra=[]
    if opt.get('resource_context'):
        for module in ('roster_child_lifetime','roster_resource_children','roster_destination_capture_context'):
            extra.append(importlib.import_module(module))
            deps[module]=hashlib.sha256((ROOT/'scripts'/f'{module}.py').read_bytes()).hexdigest()
    cache=ROOT/'build/.remaining-entry-reference'/r.key(deps);cache.mkdir(parents=True,exist_ok=True)
    from roster_reference import RosterReference
    from roster_fast import FastRosterReference
    def reference(fast=True):
        oracle=(FastRosterReference if fast else RosterReference)(exe,dump,data,module_dir=modules)
        if not fast:
            from unicorn.x86_const import UC_X86_REG_EIP
            def run(start,end):
                cpu=oracle.native.cpu
                cpu.emu_start(start,end,count=2000000)
                if cpu.reg_read(UC_X86_REG_EIP)!=end:
                    raise RuntimeError(f'Original routine at {start:#x} did not return; PC={cpu.reg_read(UC_X86_REG_EIP):#x}')
            oracle.native.run=run
        observed=EntryReference(oracle)
        r.configure(oracle);r.extensions.configure(oracle);r.spawns.configure(oracle)
        for adapter in r.SCENE_FIXES:adapter.configure(oracle)
        for adapter in extra:adapter.configure(oracle)
        return observed
    observed=None;trials=[];positive={};covered=defaultdict(list);dedup=set()
    out=Path(opt['out'])/name;out.mkdir(parents=True,exist_ok=True)
    write(out/'native-sources.json',deps)
    for target,links in sorted(incoming.items()):
        attempts=0
        for source,ordinal,condition in links:
            # Prefer short, diverse contact contexts over duplicate facings.
            selected=[];contexts=set()
            for case,tick,side,facing,contact,immediate in sorted(candidates[source],key=lambda c:(not c[4],c[1],len(c[0]['frames']))):
                context=(side,case['intent'],case['gap'],case['category'],contact,case['primary_target'])
                if context in contexts:continue
                contexts.add(context);selected.append((case,tick,side,facing,immediate))
                if len(selected)==opt.get('contexts',4):break
            for case,tick,side,facing,immediate in selected:
                for delay,command in product((0,1,3,7,15,30),command_variants(condition)):
                    masks=[mirror(m) for m in command] if not facing else command
                    # For a zero-duration source, finish the motion by its
                    # entry tick. Starting the command there misses even
                    # a two-sample jump edge. Earlier finishes exercise its
                    # real input buffer without seeding the dispatcher.
                    start=tick+2-len(masks)-delay if immediate else tick+1+delay
                    if start<0:continue
                    prefix=[list(frame) for frame in case['frames'][:start]]
                    if len(prefix)<start:continue
                    dummy=case['frames'][max(0,start-1)][1-side]&15
                    follow=[[0,dummy] if side==0 else [dummy,0] for _ in range(len(masks)+120)]
                    for i,mask in enumerate(masks):follow[i][side]=mask
                    frames=prefix+follow
                    signature=(side,r.key(frames),case['gap'],tuple(case['meter']))
                    if signature in dedup:continue
                    dedup.add(signature);attempts+=1
                    ident=f'{name}.follow.{source}-{target}.{len(trials)}'
                    probe={k:v for k,v in case.items() if k not in ('control_id','requires','outcome_error')}
                    probe.update(id=ident,category='follow-up',player=side+1,frames=frames,intent='move',
                                 source=source,primary_target=target,expected_move=_visible(table['moves'],target),requires='',
                                 prefix_case=case['id'],prefix_tick=start,link_ordinal=ordinal,
                                 entry_aligned=immediate)
                    path=cache/(r.key(probe)+'.z')
                    if path.exists():native,reason,entries=json.loads(zlib.decompress(path.read_bytes()))
                    else:
                        if observed is None:observed=reference()
                        try:native,reason,entries=observed.run(probe)
                        except (OSError,RuntimeError) as error:
                            if isinstance(error,RuntimeError) and not (
                                str(error).startswith('Original routine at ') or str(error).startswith('x86 call at ')):
                                raise
                            print(name,ident,'retrying with ordinary native memory:',error,flush=True)
                            observed=reference(False)
                            native,reason,entries=observed.run(probe)
                        r.save(path,zlib.compress(r.encode([native,reason,entries])))
                    reached=sorted(targets.intersection(m for t,s,m in entries if s==side and t>=start)) if not reason else []
                    trials.append(dict(id=ident,target=target,source=source,prefix=case['id'],tick=start,
                                       reached=reached,reason=reason,reference=str(path.relative_to(ROOT))))
                    if reached:
                        positive[ident]=probe
                        for move in reached:covered[move].append(ident)
                    if target in reached:break
                if target in covered:break
            if target in covered or attempts>=opt['attempts']:break
        print(name,target,table['moves'][target]['name'],'reached' if target in covered else 'unreached',attempts,flush=True)
        write(out/'search-progress.json',dict(targets=len(targets),covered=dict(covered),trials=len(trials)))
    (out/'inputs.jsonl').write_bytes(b''.join(r.encode(c)+b'\n' for c in positive.values()))
    report=dict(character=name,targets=len(targets),trials=trials,covered=dict(covered),positive_cases=len(positive),
                generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                context='Unmodified neutral start followed by original-reached controller prefix and authored command')
    write(out/'search-report.json',report)
    return dict(character=name,targets=len(targets),covered=len(covered),trials=len(trials),positive_cases=len(positive))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--characters',nargs='+',choices=CHARACTERS);p.add_argument('--workers',type=int,default=4)
    p.add_argument('--targets',nargs='+',type=int);p.add_argument('--attempts',type=int,default=48)
    p.add_argument('--names',nargs='+',help='Restrict targets to these exact authored move names')
    p.add_argument('--prefix-results',nargs='+',type=Path,default=[])
    p.add_argument('--verified-roots',nargs='+',type=Path,default=[])
    p.add_argument('--remaining-ledger',type=Path,help='Restrict search to the current unverified inventory')
    p.add_argument('--entry-prefixes',action='store_true',help='Include immediate sources observed by original move-entry hooks')
    p.add_argument('--prefix-only',action='store_true',help='Use only the supplied earned input prefixes')
    p.add_argument('--resource-context',action='store_true',help='Run original resource children and command captures')
    p.add_argument('--contexts',type=int,default=4,help='Maximum distinct earned contexts per source')
    a=p.parse_args();opt=dict(out=str(a.out.resolve()),targets=a.targets,names=a.names,attempts=a.attempts,
        prefix_results=[str(p.resolve()) for p in a.prefix_results],verified_roots=[str(p.resolve()) for p in a.verified_roots],
        remaining_ledger=str(a.remaining_ledger.resolve()) if a.remaining_ledger else None,entry_prefixes=a.entry_prefixes,
        prefix_only=a.prefix_only,resource_context=a.resource_context,contexts=a.contexts)
    with ProcessPoolExecutor(a.workers,max_tasks_per_child=1) as pool:
        rows=list(pool.map(search,[(n,opt) for n in (a.characters or CHARACTERS)]))
    write(a.out/'summary.json',dict(characters=rows,covered=sum(r['covered'] for r in rows),trials=sum(r['trials'] for r in rows)))

if __name__=='__main__':main()
