"""Strict saved comparison of original regular-tag point and child contacts."""
import argparse,hashlib,json,struct
from pathlib import Path

FIELDS='move pose record left role meter x y vx vy life stop stun hits blocks contacts'.split()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def same(x,y):return x==y or struct.pack('<f',float(x))==struct.pack('<f',float(y))
def main():
    c=argparse.ArgumentParser(description=__doc__)
    for n in ('reference','host','restored','binary','manifest','out'):c.add_argument('--'+n,type=Path,required=True)
    a=c.parse_args();manifest=json.loads(a.manifest.read_bytes());assert manifest['compile_source_pins_unchanged'] and digest(a.binary)==manifest['binary_sha256']
    assert a.host.read_bytes()==a.restored.read_bytes(),'contact replay or final checksum differs'
    host={};checksums={};events={}
    for line in a.host.read_text().splitlines():
        if line.startswith('EVENT'):
            _,ident,tick,slot,kind,value=line.split()
            if int(tick)>=30:events.setdefault((ident,int(slot)),[]).append(dict(tick=int(tick),kind=kind,id=int(value)))
            continue
        if line.startswith('CHECKSUM'):
            _,ident,value=line.split();checksums[ident]=value;continue
        ident,tick,active,*raw=line.split();v=list(map(float,raw))
        host.setdefault(ident,[]).append(dict(tick=int(tick),active=int(active),bodies=[dict(zip(FIELDS,v[i:i+16])) for i in (0,16)],enemy=dict(zip(FIELDS,v[32:48])),totals=v[48:]))
    reference=json.loads(a.reference.read_bytes());expected={r['id']:r for r in reference['results']}
    assert set(host)==set(expected)==set(checksums) and len(expected)==20
    first={};counts={};hitcases=[];event_diffs=[];event_count=0
    for ident,case in expected.items():
        assert case['active_pair_separation'] and len(host[ident])==len(case['rows'])==500
        assert [r['tick'] for r in case['handoffs']]==[30,250]
        if case['control']=='whiff':assert not case['contacts']
        else:assert case['contacts'];hitcases.append(dict(id=ident,contacts=case['contacts']))
        if case['control']=='return-hit':assert any(c['kind']=='point' and c['source']=='filia' and c['tick']>=250 for c in case['contacts']),'return control did not earn Filia entry contact'
        for slot,emitted in enumerate(case['events']):
            native_events=[{k:e[k] for k in ('tick','kind','id')} for e in emitted if e['tick']>=30]
            host_events=events.get((ident,slot),[]);event_count+=len(native_events)
            if native_events!=host_events:event_diffs.append(dict(id=ident,slot=slot,native=native_events,host=host_events))
        for tick in range(30,500):
            native=case['rows'][tick];actual=host[ident][tick]
            if native['active']!=actual['active']:first.setdefault((ident,'active'),[tick,native['active'],actual['active']])
            for target in (0,1,'enemy'):
                x,y=(native['enemy'],actual['enemy']) if target=='enemy' else (native['bodies'][target],actual['bodies'][target])
                fields=list(FIELDS)
                if y['record']<0:fields.remove('record');fields.remove('left')
                for field in fields:
                    counts[field]=counts.get(field,0)+1
                    if not same(x[field],y[field]):first.setdefault((ident,f'{target}.{field}'),[tick,x[field],y[field]])
            assert not any(p['holding'] for p in native['bodies']) and not native['enemy']['holding']
            assert not any(actual['totals'][2:]),'host accidentally entered capture'
    diffs=[dict(id=ident,field=field,tick=v[0],native=v[1],host=v[2]) for (ident,field),v in first.items()]
    report=dict(status='different' if diffs or event_diffs else 'matched',cases=20,observations=counts,differences=diffs,hitcases=hitcases,
                authored_events=event_count,event_differences=event_diffs,event_order_scope='per actor',
                restored=True,checksums=checksums,sources={n:digest(getattr(a,n)) for n in ('reference','host','restored','binary','manifest')})
    a.out.write_text(json.dumps(report,indent=2)+'\n');print(report['status'],len(diffs),'differing case fields',len(event_diffs),'event cases')
    for row in diffs[:30]:print(row)
    return int(bool(diffs or event_diffs))
if __name__=='__main__':raise SystemExit(main())
