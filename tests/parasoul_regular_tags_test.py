"""Strict saved checks for the private unopposed regular-tag dispatcher."""
import argparse
import hashlib
import json
from pathlib import Path
import struct


def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def same(a,b):return a==b or struct.pack('<f',float(a))==struct.pack('<f',float(b))


def main():
    c=argparse.ArgumentParser(description=__doc__)
    for name in ('reference','host','restored','annie','annie_reference','binary','manifest','out'):
        c.add_argument('--'+name.replace('_','-'),type=Path,required=True)
    a=c.parse_args();reference=json.loads(a.reference.read_bytes());manifest=json.loads(a.manifest.read_bytes())
    assert digest(a.binary)==manifest['binary_sha256'] and manifest['compile_source_pins_unchanged']
    assert a.host.read_bytes()==a.restored.read_bytes(),'restored rows or shipping checksums differ'
    fields=['move','pose','record','left','role','meter','x','y','vx','vy']
    host={};checksums={}
    for line in a.host.read_text().splitlines():
        if line.startswith('CHECKSUM'):
            _,key,value=line.split();checksums[key]=value;continue
        ident,tick,active,*v=line.split()
        bodies=[dict(zip(fields,map(float,v[i:i+10]))) for i in (0,10)]
        host.setdefault(ident,[]).append(dict(tick=int(tick),active=int(active),bodies=bodies))
    expected={r['id']:r for r in reference['results']}
    assert set(host)==set(expected)==set(checksums) and len(host)==8
    differences=[];counts=dict(cases=8,ticks=0,actor_ticks=0,authored_clock_ticks=0)
    for key,original in expected.items():
        actual=host[key];rows=original['rows']
        assert original.get('unopposed_rectangles_verified') is True,'reference did not prove disjoint original rectangles'
        assert original['gap']==1600 and original['enemy_keys']==[8 if t in (60,280) else 0 for t in range(500)]
        assert len(actual)==len(rows)==len(original['keys'])==500
        assert [h['tick'] for h in original['handoffs']]==[30,250]
        assert all(h['animation_mode']==0 for h in original['handoffs'])
        assert [(i,r['active']) for i,r in enumerate(actual) if i and r['active']!=actual[i-1]['active']]==[(30,1),(250,0)]
        first=None
        # Both authored bodies are observed from the first request onward.
        # Initial hidden bench clocks are setup diagnostics, not comparison credit.
        for tick in range(30,500):
            x,y=rows[tick],actual[tick];assert x['tick']==y['tick']==tick
            d={}
            if x['active']!=y['active']:d['active']=[x['active'],y['active']]
            for slot in (0,1):
                nx,hy=x['bodies'][slot],y['bodies'][slot]
                assert hy['move']>=0,'missing retained body observation'
                observe=['move','pose','role','meter','x','y','vx','vy']
                if hy['record']>=0:
                    observe+=['record','left'];counts['authored_clock_ticks']+=1
                for f in observe:
                    if not same(nx[f],hy[f]):d[f'{slot}.{f}']=[nx[f],hy[f]]
                counts['actor_ticks']+=1
            if d and first is None:first=dict(id=key,tick=tick,differences=d)
            counts['ticks']+=1
        if first:differences.append(first)
    # Annie's independent 908-key original controls retain their own scope.
    annie_original=json.loads(a.annie_reference.read_bytes())['results']
    annie_host={};key=None
    for line in a.annie.read_text().splitlines():
        if line.startswith('TRACE_BEGIN'):
            _,p,r,o=line.split();key=f'annie.p{p}.star.vs-{o}.'+('r' if r=='1' else 'l');annie_host[key]=[]
        elif line=='TRACE_END':key=None
        elif key:
            values=list(map(float,line.split()));annie_host[key].append(values)
    assert len(annie_host)==len(annie_original)==8
    annie_differences=[];annie_ticks=0
    for case in annie_original:
        rows=annie_host[case['id']];assert len(rows)==601
        first=None
        for row in rows:
            tick=int(row[0]);n=case['rows'][tick]
            d={f:[left,right] for f,left,right in [('active',n['active'],row[1]),('gauge',n['gauge'],row[7]),('managers',n['managers'],row[8])] if not same(left,right)}
            if d and first is None:first=dict(id=case['id'],tick=tick,differences=d)
            annie_ticks+=1
        if first:annie_differences.append(first)
    result=dict(scope='unopposed role/body clocks from first request; prepared bench prefix excluded',
                counts=counts,differences=differences,annie_ticks=annie_ticks,annie_differences=annie_differences,
                reference_sha256=digest(a.reference),host_sha256=digest(a.host),restored_sha256=digest(a.restored),
                annie_sha256=digest(a.annie),annie_reference_sha256=digest(a.annie_reference),binary_sha256=digest(a.binary),
                source_manifest_sha256=digest(a.manifest),restored=True,shipping_checksums=checksums,
                original_rectangles_verified=True,environment=dict(initial_gap=1600,enemy_jump_ticks=[60,280]),
                status='different' if differences or annie_differences else 'matched')
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(result,indent=2)+'\n')
    print(result['status'],counts,'Annie',annie_ticks,'ticks',len(annie_differences),'differing cases')
    for diff in differences+annie_differences:print(diff)
    return int(result['status']!='matched')
if __name__=='__main__':raise SystemExit(main())
