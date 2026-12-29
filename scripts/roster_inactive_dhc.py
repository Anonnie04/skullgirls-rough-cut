"""Diagnostic Painwheel DHC4 with explicit bit17, never legal-entry credit."""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
from types import SimpleNamespace

import roster_sequels as sequel
from roster_inventory import ROOT
from roster_reference import RosterReference
from roster_reserve_tools import compare


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
    binary=a.build/'filia-trace.exe';dump=a.build/'skullgirls-foit-dump.exe';data=ROOT/'runtime/data02'
    exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe'
    cases=[dict(c,id=c['id']+'.injected-bit17',negative=False,flags=1<<17)
           for c in sequel.cases(binary,data,'painwheel') if c['target']==535]
    # Viewport is a separately declared input to the original leap fixture.
    for case,row in sequel.requests(binary,data,cases):
        if isinstance(row,str):raise RuntimeError(f"{case['id']}: {row}")
        case['view']=list(row[3:5])
    actual=sequel.host(binary,data,cases);restored=sequel.host(binary,data,list(reversed(cases)),True)
    original_prepare=sequel.prepare
    def prepare(oracle,actor,case):
        # The producer audit found no legal setter. This is intentionally
        # an injected precondition for the otherwise inactive body only.
        actor.dispatch([[1,False,[0,0x3f800000],[0,0],[32,0x41880000]]])
        original_prepare(oracle,actor,case)
    sequel.prepare=prepare
    original_gregor=sequel.gregor;availability={}
    def gregor(oracle,case):
        key=(case['player'],case['right'],tuple(case['keys'][:-1]));actors=[]
        scene=oracle.collision;create=scene.participants
        def participants(*args,**kw):
            pair=create(*args,**kw);actors[:]=pair;return pair
        scene.participants=participants
        try:origin,tick,state=original_gregor(oracle,case)
        finally:scene.participants=create
        if key not in availability:
            from unicorn.x86_const import UC_X86_REG_EBP,UC_X86_REG_EDI,UC_X86_REG_ECX
            point=actors[case['player']-1];n=oracle.native;cpu=n.cpu
            n.put(point.tables.definitions[point.current]+0x14,'B',point.move['type'])
            n.put(n.stack-0x120,'I',point.actor);n.put(n.stack-0x124,'I',3*(case['player']-1))
            n.put(n.stack-0x134,'I',0)
            cpu.reg_write(UC_X86_REG_EBP,n.stack);cpu.reg_write(UC_X86_REG_EDI,point.viewport.base)
            n.run(0x58d05a,0x58d0cb)
            value=cpu.reg_read(UC_X86_REG_ECX)
            availability[key]=value if value<0x80000000 else value-0x100000000
        return origin,tick,state|{0x22:availability[key]}
    sequel.gregor=gregor
    select=importlib.import_module('verify-roster-sequel-destinations').select
    oracle=RosterReference(exe,dump,data,ROOT/'output/native-compare-deps');oracle.native.set_floor(64)
    results=[]
    for case in cases:
        original=dict(frames=[],selection=select(oracle,case))
        assert original['selection']['command']==535 and original['selection']['tick']==len(case['keys'])-1
        sequel.measure(oracle,case,original)
        result=compare(case,original,actual[case['id']],restored[case['id']])
        result.update(legal_entry_verified=False,original=original)
        results.append(result)
        print(case['id'],result['status'],flush=True)
    report=dict(scope=__doc__,context='Prepared reserve with injected bit17; original Gregor window, original selector, separate declared-viewport leap and super debit checks.',
        verified={},results=results,cases=cases,
        sources={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (exe,binary,dump,Path(__file__),Path(sequel.__file__))})
    (a.out/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':main()
