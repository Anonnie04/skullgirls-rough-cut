"""Save original and host post-tick numeric state for one reproducible input case."""
import argparse,importlib,json,math,struct,subprocess
from pathlib import Path
from roster_inventory import ROOT

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--inputs',type=Path,required=True);p.add_argument('--case',required=True)
    p.add_argument('--binary',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    case=next(c for c in map(json.loads,a.inputs.read_bytes().splitlines()) if c['id']==a.case)
    import roster_native
    roster_native.install();r=importlib.import_module('compare-roster')
    from roster_reference import RosterReference
    oracle=RosterReference(ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe',
        ROOT/'build/roster-c64-firstpass/skullgirls-foit-dump.exe',ROOT/'runtime/data02',ROOT/'output/native-compare-deps')
    r.configure(oracle);r.extensions.configure(oracle);r.spawns.configure(oracle)
    for adapter in r.SCENE_FIXES:adapter.configure(oracle)
    scene=oracle.collision;create=scene.participants;actors=[]
    def participants(*args):
        pair=create(*args);actors[:]=pair;return pair
    scene.participants=participants
    def clean(v):return v if math.isfinite(v) else None
    original=[]
    for row in oracle.run_case(case):
        for side,actor in enumerate(actors):
            original.append(dict(tick=row['tick'],side=side,
                values=list(map(clean,struct.unpack('<177f',oracle.native.cpu.mem_read(actor.actor,177*4)))),
                flags=int.from_bytes(oracle.native.cpu.mem_read(actor.actor+0x2c4,12),'little'),
                engine_flags=struct.unpack('<I',oracle.native.cpu.mem_read(actor.actor+0x364,4))[0]))
    result=subprocess.run([a.binary,ROOT/'runtime/data02','--roster-engine-state'],
        input=''.join(r.serialize([case])),text=True,capture_output=True,check=True,timeout=600)
    host=[]
    for line in result.stderr.splitlines():
        fields=line.split()
        if fields and fields[0]=='STATE':
            _,ident,tick,side,*values=fields
            assert ident==case['id'] and len(values)==178
            bits=values.pop();flags=sum(1<<i for i,b in enumerate(bits[:96]) if b=='1')
            host.append(dict(tick=int(tick),side=int(side),values=[clean(float(v)) for v in values],flags=flags))
    assert len(original)==len(host)==len(case['frames'])*2
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(dict(case=case,original=original,host=host),indent=2,allow_nan=False)+'\n')
    print(case['id'],len(host),'actor states saved')

if __name__=='__main__':main()
