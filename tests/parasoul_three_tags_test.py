"""Saved strict original three-member handoff, carrier and event checks."""
import argparse,hashlib,json,struct
from pathlib import Path
FIELDS='move pose record left role rank meter x y vx vy facing'.split()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def same(a,b):return a==b or struct.pack('<f',float(a))==struct.pack('<f',float(b))
def main():
    c=argparse.ArgumentParser(description=__doc__)
    for n in ('reference','host','restored','binary','manifest','out'):c.add_argument('--'+n,type=Path,required=True)
    a=c.parse_args();m=json.loads(a.manifest.read_bytes());assert digest(a.binary)==m['binary_sha256'] and m['compile_source_pins_unchanged']
    assert a.host.read_bytes()==a.restored.read_bytes(),'three-member restore changed rows/events/checksum'
    host={};events={};bikes={};checksums={}
    for line in a.host.read_text().splitlines():
        parts=line.split()
        if parts[0]=='EVENT':
            _,key,tick,slot,kind,value=parts
            if int(tick)>=30:events.setdefault((key,int(slot)),[]).append(dict(tick=int(tick),kind=kind,id=int(value)))
        elif parts[0]=='BIKE':
            _,key,tick,slot,move,pose,x,y,facing=parts
            bikes.setdefault((key,int(tick)),[]).append(dict(slot=int(slot),move=int(move),pose=int(pose),x=float(x),y=float(y),facing=int(facing)))
        elif parts[0]=='CHECKSUM':_,key,value=parts;checksums[key]=value
        else:
            key,tick,active,*v=parts;host.setdefault(key,[]).append(dict(tick=int(tick),active=int(active),bodies=[dict(zip(FIELDS,map(float,v[i:i+12]))) for i in (0,12,24)]))
    expected={r['id']:r for r in json.loads(a.reference.read_bytes())['results']}
    assert set(host)==set(expected)==set(checksums) and len(host)==16
    first={};event_diffs=[];bike_diffs={};counts=dict(cases=16,ticks=0,actors=0,clocks=0,events=0,visible_bikes=0)
    for key,n in expected.items():
        rows=host[key];assert len(rows)==len(n['rows'])==750
        assert {h['new_slot'] for h in n['handoffs']}=={0,1,2}
        assert all(h['animation_mode']==0 for h in n['handoffs'])
        for slot,es in enumerate(n['events']):
            wanted=[{k:e[k] for k in ('tick','kind','id')} for e in es if e['tick']>=30];actual=events.get((key,slot),[]);counts['events']+=len(wanted)
            if wanted!=actual:event_diffs.append(dict(id=key,slot=slot,native=wanted,host=actual))
        for tick in range(30,750):
            x,y=n['rows'][tick],rows[tick];counts['ticks']+=1
            if x['active']!=y['active']:first.setdefault((key,'active'),[tick,x['active'],y['active']])
            for slot in range(3):
                nx,hy=x['bodies'][slot],y['bodies'][slot];fields=list(FIELDS);counts['actors']+=1
                if hy['record']<0:fields.remove('record');fields.remove('left')
                else:counts['clocks']+=1
                for f in fields:
                    if not same(nx[f],hy[f]):first.setdefault((key,f'{slot}.{f}'),[tick,nx[f],hy[f]])
            # This is visible departure coverage only. The reference does not
            # model the later global child-removal stage outside the viewport.
            for bike in x['bikes']:
                slot=bike['slot'];owner=x['bodies'][slot]
                if bike['pose']<=1 or owner['role'] or owner['pose']<=1 or not x['bounds'][0]<=bike['x']<=x['bounds'][1]:continue
                counts['visible_bikes']+=1;found=[b for b in bikes.get((key,tick),[]) if b['slot']==slot]
                if len(found)!=1:bike_diffs.setdefault((key,slot),dict(tick=tick,native=bike,host=found));continue
                diff={f:[bike[f],found[0][f]] for f in ('move','pose','x','y','facing') if not same(bike[f],found[0][f])}
                if diff:bike_diffs.setdefault((key,slot),dict(tick=tick,differences=diff))
    differences=[dict(id=k,field=f,tick=v[0],native=v[1],host=v[2]) for (k,f),v in first.items()]
    bd=[dict(id=k,slot=s,**v) for (k,s),v in bike_diffs.items()]
    result=dict(status='different' if differences or event_diffs or bd else 'matched',counts=counts,differences=differences,event_differences=event_diffs,bike_differences=bd,restored=True,checksums=checksums,
                sources={n:digest(getattr(a,n)) for n in ('reference','host','restored','binary','manifest')})
    a.out.write_text(json.dumps(result,indent=2)+'\n');print(result['status'],counts,len(differences),'body fields',len(event_diffs),'event cases',len(bd),'bike cases')
    for d in differences[:20]+bd[:8]:print(d)
    return int(result['status']!='matched')
if __name__=='__main__':raise SystemExit(main())
