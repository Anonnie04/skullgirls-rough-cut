"""Replay complete combat/recovery suites with original and host entry observers.

Keep legal from-neutral combat and prepared recovery contexts distinct. This
runner never changes the reference to match the host and never promotes an
unsupported or unreached action. Native-only preparation can run during builds.
"""
import argparse
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
import hashlib,importlib,json,re,subprocess,sys,zlib
from pathlib import Path
from types import SimpleNamespace
from roster_entry_reference import EntryReference
from roster_inventory import CHARACTERS

ROOT=Path(__file__).resolve().parents[1]
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2)+'\n')

def worker(task):
    name,opt=task
    import roster_native
    if opt['suite']=='recovery':
        import roster_recovery_contacts
        roster_recovery_contacts.install()
    else:roster_native.install()
    runner=importlib.import_module('compare-roster')
    origin=(Path(opt['input_root']) if opt.get('input_root') else ROOT/('build/roster-recovery52' if opt['suite']=='recovery' else 'build/roster-full64'))/name
    cases=[json.loads(line) for line in (origin/'inputs.jsonl').read_bytes().splitlines()]
    if opt.get('case_pattern'):cases=[c for c in cases if re.search(opt['case_pattern'],c['id'])]
    output=Path(opt['out'])/opt['suite']/name;output.mkdir(parents=True,exist_ok=True)
    inputs=b''.join(runner.encode(c)+b'\n' for c in cases);(output/'inputs.jsonl').write_bytes(inputs)
    baseline=json.loads((ROOT/'build/destination-implementation/implementation-ledger.json').read_bytes())
    targets={r['target'] for r in baseline['destinations'] if r['character']==name and r['status']=='not_yet_verified'}
    exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe';dump=ROOT/'build/roster-c64-firstpass/skullgirls-foit-dump.exe'
    data=ROOT/'runtime/data02';modules=ROOT/'output/native-compare-deps'
    args=SimpleNamespace(exe=exe,data=data,modules=modules,fast=True)
    sources=runner.dependencies(args,dump,name)
    sources['entry-observer']=sha(ROOT/'scripts/roster_entry_reference.py')
    if opt.get('point_tears'):sources['point-tears']=sha(ROOT/'scripts/roster_point_tears.py')
    if opt.get('flight_bounds'):sources['flight-bounds']=sha(ROOT/'scripts/roster_followup_context.py')
    if opt.get('child_lifetimes'):sources['child-lifetimes']=sha(ROOT/'scripts/roster_child_lifetime.py')
    if opt.get('resource_children'):sources['resource-children']=sha(ROOT/'scripts/roster_resource_children.py')
    if opt.get('capture_release'):sources['capture-release']=sha(ROOT/'scripts/roster_capture_release.py')
    if opt.get('disjoint_projectiles'):sources['disjoint-projectiles']=sha(ROOT/'scripts/roster_disjoint_projectiles.py')
    if opt.get('mixed_opponents'):sources['mixed-opponents']=sha(ROOT/'scripts/roster_mixed_opponents.py')
    if opt.get('destination_helpers'):
        sources['destination-helpers']=sha(ROOT/'scripts/roster_destination_helpers.py')
        sources['destination-wall-impact']=sha(ROOT/'scripts/roster_wall_impact.py')
    if opt.get('command_captures'):
        sources['destination-captures']=sha(ROOT/'scripts/roster_destination_capture_context.py')
        sources['command-captures']=sha(ROOT/'scripts/roster_command_reference.py')
    if opt['suite']=='recovery':sources['entry-installation']='before-scene-adapters-v1'
    cache=ROOT/'build/.remaining-entry-reference'/runner.key(sources);cache.mkdir(parents=True,exist_ok=True)
    write(output/'native-sources.json',sources)
    # Recovery temporarily replaces participants with its captured factory.
    # Observe the base factory before adapters wrap it, retaining every real
    # point without changing either their setup or the original function.
    from roster_fast import FastRosterReference
    from roster_reference import RosterReference
    def reference(fast=True):
        oracle=(FastRosterReference if fast else RosterReference)(exe,dump,data,module_dir=modules)
        if not fast:
            # Large roster command tables can exceed the older Filia-only
            # instruction ceiling. Execute to the same original return PC;
            # an exhausted budget remains an error, never a valid trace.
            from unicorn.x86_const import UC_X86_REG_EIP
            def run(start,end):
                cpu=oracle.native.cpu
                cpu.emu_start(start,end,count=2000000)
                if cpu.reg_read(UC_X86_REG_EIP)!=end:
                    raise RuntimeError(f'Original routine at {start:#x} did not return; PC={cpu.reg_read(UC_X86_REG_EIP):#x}')
            oracle.native.run=run
        observed=EntryReference(oracle)
        runner.configure(oracle)
        runner.extensions.configure(oracle)
        runner.spawns.configure(oracle)
        for adapter in runner.SCENE_FIXES:adapter.configure(oracle)
        if opt.get('disjoint_projectiles'):
            import roster_disjoint_projectiles
            roster_disjoint_projectiles.configure(oracle)
        if opt.get('point_tears'):
            import roster_point_tears
            roster_point_tears.configure(oracle)
        if opt.get('flight_bounds'):
            import roster_followup_context
            roster_followup_context.configure(oracle)
        if opt.get('child_lifetimes'):
            import roster_child_lifetime
            roster_child_lifetime.configure(oracle)
        if opt.get('resource_children'):
            import roster_resource_children
            roster_resource_children.configure(oracle)
        if opt.get('command_captures'):
            import roster_destination_capture_context
            roster_destination_capture_context.configure(oracle)
        if opt.get('capture_release'):
            import roster_capture_release
            roster_capture_release.configure(oracle)
        if opt.get('mixed_opponents'):
            import roster_mixed_opponents
            roster_mixed_opponents.configure(oracle)
        if opt.get('destination_helpers'):
            import roster_destination_helpers
            roster_destination_helpers.configure(oracle)
        return observed
    observed=reference()
    retries=[]
    binary=Path(opt['binary']);digest=None if opt['native_only'] else sha(binary)
    results=[];observations={};verified=defaultdict(list);entry_mismatches=[]
    batch_size=opt['batch']
    for offset in range(0,len(cases),batch_size):
        batch=cases[offset:offset+batch_size];hosts=[];entries=[]
        if not opt['native_only']:
            for restore in (False,True):
                ordered=list(reversed(batch)) if restore else batch
                p=subprocess.run([binary,data,'--roster-destinations'+('-restore' if restore else '')],
                    input=''.join(runner.serialize(ordered)).encode(),capture_output=True,check=True,timeout=600)
                hosts.append(runner.filia.parse(p.stdout,ordered));index=defaultdict(list)
                for line in p.stderr.decode().splitlines():
                    kind,key,tick,side,move=line.split();assert kind=='ENTRY'
                    index[key].append([int(tick),int(side),int(move)])
                entries.append(index)
        for case in batch:
            path=cache/(runner.key(case)+'.z')
            if path.exists():frames,reason,native_entries=json.loads(zlib.decompress(path.read_bytes()))
            else:
                write(output/'current-native-case.json',dict(id=case['id']))
                try:frames,reason,native_entries=observed.run(case)
                except (OSError,RuntimeError) as error:
                    if isinstance(error,RuntimeError) and not (
                        str(error).startswith('Original routine at ') or str(error).startswith('x86 call at ')
                        or str(error).startswith('Nonterminating marker loop in move ')):
                        raise
                    # Discard the failed arena completely. The ordinary
                    # backend executes the same original instructions using
                    # Unicorn-owned memory; never cache an interrupted run.
                    print(name,'retrying',case['id'],'with ordinary native memory:',error,flush=True)
                    observed=reference(False);retries.append(case['id'])
                    frames,reason,native_entries=observed.run(case)
                path.write_bytes(zlib.compress(runner.encode([frames,reason,native_entries])))
            if opt['native_only']:
                results.append(dict(id=case['id'],frames=len(frames),reason=reason));continue
            ident=case['id'];side=case['player']-1
            result=runner.compare(case,hosts[0][ident],hosts[1][ident],frames,reason)
            result['entry_restore_equal']=entries[0][ident]==entries[1][ident]
            result['entry_matches']=[];result['entry_mismatches']=[]
            # A search may reach another genuine destination while its
            # requested follow-up fails. Keep that failed intent unchanged;
            # optionally verify only entries actually observed in the x86
            # execution, with a complete matching gameplay/restore trace.
            eligible=result['status']=='matched' or (opt.get('include_observed') and
                result['status']=='unreached' and not reason and result['checked']==len(case['frames']))
            if eligible and not result.get('first') and not result.get('rollback') and result['entry_restore_equal']:
                # A mirror replay also exercises this character's defense.
                # Credit the actual recipient separately, with its own entry
                # times; a successful attack alone does not prove defense.
                for checked_side in ((0,1) if case['opponent']==name else (side,)):
                    for target in sorted(targets.intersection(m for t,s,m in native_entries if s==checked_side)):
                        original=[t for t,s,m in native_entries if s==checked_side and m==target]
                        actual=[t for t,s,m in entries[0][ident] if s==checked_side and m==target]
                        evidence=dict(case=ident,side=checked_side,ticks=original)
                        if original==actual:
                            result['entry_matches'].append(target);verified[target].append(evidence)
                        else:result['entry_mismatches'].append(dict(target=target,side=checked_side,original=original,host=actual))
            observations[ident]=dict(original=native_entries,host=entries[0][ident],restored=entries[1][ident])
            result['reference']=str(path.relative_to(ROOT)).replace('\\','/')
            results.append(result)
        print(opt['suite'],name,min(offset+batch_size,len(cases)),'/',len(cases),flush=True)
    if digest:assert digest==sha(binary),'Host changed during verification'
    report=dict(character=name,suite=opt['suite'],context='prepared recovery opportunity' if opt['suite']=='recovery' else 'from neutral',
        observed_entry_policy=bool(opt.get('include_observed')),ordinary_instruction_limit=2000000,
        cases=len(cases),verified=dict(verified),reference_retries=retries,simulator_sha256=digest,inputs_sha256=hashlib.sha256(inputs).hexdigest(),
        counts=dict(Counter(r.get('status','native_only') for r in results)),results=results,
        gameplay_differences=sum(bool(r.get('first') or r.get('rollback') or r.get('entry_restore_equal') is False) for r in results))
    write(output/('native-report.json' if opt['native_only'] else 'report.json'),report)
    if observations:write(output/'entries.json',observations)
    return {k:v for k,v in report.items() if k!='results'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--suite',choices=('combat','recovery'),required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--characters',nargs='+',choices=CHARACTERS);p.add_argument('--workers',type=int,default=6)
    p.add_argument('--batch',type=int,default=256)
    p.add_argument('--case-pattern',help='Optional diagnostic subset of case IDs')
    p.add_argument('--input-root',type=Path,help='Alternate saved from-neutral input streams')
    p.add_argument('--native-only',action='store_true')
    p.add_argument('--point-tears',action='store_true',help='Include original point-to-own-tear collision pass')
    p.add_argument('--flight-bounds',action='store_true',help='Publish original viewport for all Painwheel flight/cancel records')
    p.add_argument('--child-lifetimes',action='store_true',help='Stop immediate child scans at the original destroy guard')
    p.add_argument('--resource-children',action='store_true',help='Run the original Squigly charge flame manager')
    p.add_argument('--command-captures',action='store_true',help='Run original turn-counter and command-grab handoffs')
    p.add_argument('--capture-release',action='store_true',help='Run original zero-selector capture release after immediate cancels')
    p.add_argument('--disjoint-projectiles',action='store_true',help='Allow original projectile scans beside a disjoint point attack')
    p.add_argument('--mixed-opponents',action='store_true',help='Instantiate original tables for both sides of a non-mirror matchup')
    p.add_argument('--destination-helpers',action='store_true',help='Run original Eliza nose and Beowulf snapback helper actors')
    p.add_argument('--include-observed',action='store_true',help='Verify actual native entries even when another requested follow-up was not reached')
    p.add_argument('--binary',type=Path,default=ROOT/'build/roster-current-release/filia-trace.exe')
    a=p.parse_args();opt=dict(suite=a.suite,out=str(a.out.resolve()),binary=str(a.binary.resolve()),native_only=a.native_only,batch=a.batch,case_pattern=a.case_pattern,input_root=str(a.input_root.resolve()) if a.input_root else None,point_tears=a.point_tears,flight_bounds=a.flight_bounds,include_observed=a.include_observed)
    opt['child_lifetimes']=a.child_lifetimes
    opt['resource_children']=a.resource_children
    opt['command_captures']=a.command_captures
    opt['capture_release']=a.capture_release
    opt['disjoint_projectiles']=a.disjoint_projectiles
    opt['mixed_opponents']=a.mixed_opponents
    opt['destination_helpers']=a.destination_helpers
    with ProcessPoolExecutor(a.workers,max_tasks_per_child=1) as pool:rows=list(pool.map(worker,[(c,opt) for c in (a.characters or CHARACTERS)]))
    report=dict(suite=a.suite,cases=sum(r['cases'] for r in rows),verified=sum(len(r['verified']) for r in rows),
        gameplay_differences=sum(r['gameplay_differences'] for r in rows),characters=rows)
    write(a.out/a.suite/('native-summary.json' if a.native_only else 'summary.json'),report)
    print(a.suite,report['cases'],'cases;',report['verified'],'verified;',report['gameplay_differences'],'differences',flush=True)

if __name__=='__main__':main()
