"""Produce conservative destination credit from complete original-entry reports."""
import argparse,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--reports',type=Path,default=root/'build/destination-implementation')
out=parser.parse_args().reports.resolve()
residual=json.loads((root/'build/destination-audit/explained/destinations.json').read_bytes())
reports=list((out/'entries-positive').glob('*/report.json'))
assert {p.parent.name for p in reports}=={r['character'] for r in residual},'Incomplete character reports'
pins={}
ledger={(r['character'],r['target']):dict(character=r['character'],target=r['target'],name=r['name'],route=r['route'],
        status='not_yet_verified',evidence=[],pseudocode='build/destination-audit/explained/'+r['pseudocode']) for r in residual}
for path in reports:
    for name in ('report.json','host-entries.json','native-entries.json','inputs.jsonl','native-sources.json'):
        source=path.parent/name
        pins[str(source.relative_to(root)).replace('\\','/')]=hashlib.sha256(source.read_bytes()).hexdigest()
    report=json.loads(path.read_bytes());host=json.loads((path.parent/'host-entries.json').read_bytes())
    native=json.loads((path.parent/'native-entries.json').read_bytes())
    cases={c['id']:c for c in map(json.loads,(path.parent/'inputs.jsonl').read_text().splitlines())}
    for result in report['results']:
        if result['status']!='matched' or result.get('first') or result.get('rollback') or not result['entries_restore_equal']:continue
        case=cases[result['id']];side=case['player']-1
        for target in {m for t,s,m in native[result['id']] if s==side}:
            row=ledger.get((report['character'],target))
            if row is None:continue
            before=[t for t,s,m in native[result['id']] if s==side and m==target]
            after=[t for t,s,m in host[result['id']] if s==side and m==target]
            if before!=after:continue
            row['status']='verified_legal_input_trace'
            row['evidence'].append(dict(report=str(path.relative_to(root)).replace('\\','/'),case=result['id'],ticks=before))
tags=out/'tags'
if json.loads((tags/'three-comparison.json').read_bytes())['status']=='matched':
    for line in (tags/'three.tsv').read_text().splitlines():
        parts=line.split()
        if parts[0] in ('EVENT','BIKE','CHECKSUM'):continue
        key,tick,active,*values=parts
        if int(tick)<30:continue
        first=key.split('.')[0];second='filia' if first=='parasoul' else 'parasoul'
        for slot,char in enumerate((first,second,first)):
            target=int(values[slot*12]);row=ledger.get((char,target))
            if row is None or row['status']=='verified_legal_input_trace':continue
            row['status']='verified_regular_tag_trace'
            if not row['evidence']:row['evidence'].append(dict(report='build/destination-implementation/tags/three-comparison.json',case=key,tick=int(tick),slot=slot))
from collections import Counter
rows=list(ledger.values());counts=Counter(r['status'] for r in rows)
new_dash=[r for r in rows if r['name']=='DashBranch' and r['status'].startswith('verified')]
report=dict(scope='Bounded implementation evidence for the 1644 original residual destinations; not all incoming links or full-character acceptance',
            counts=dict(counts),confirmed=sum(v for k,v in counts.items() if k.startswith('verified')),new_authored_dash_destinations=len(new_dash),
            input_report_sha256=pins,
            characters={c:dict(Counter(r['status'] for r in rows if r['character']==c)) for c in dict.fromkeys(r['character'] for r in rows)},destinations=rows)
(out/'implementation-ledger.json').write_text(json.dumps(report,indent=2)+'\n')
print({k:v for k,v in report.items() if k not in ('destinations','characters','input_report_sha256')})
print('tag destinations',[(r['character'],r['target'],r['name']) for r in rows if r['status']=='verified_regular_tag_trace'])
