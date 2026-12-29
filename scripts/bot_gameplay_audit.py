"""Rank bot gameplay suspicions; a long wait alone is not a confirmed bug."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


def inspect(path):
    rows=[[],[]]
    with path.open(encoding='utf-8') as file:
        for row in csv.DictReader(file):
            assert None not in row and None not in row.values(), f'Truncated row: {path}'
            side=int(row['side']);assert side in (0,1),path
            assert int(row['tick'])==len(rows[side]), f'Missing or repeated tick: {path}, side {side}'
            rows[side].append(row)
    assert len(rows[0])==len(rows[1])>0, f'Incomplete actor stream: {path}'
    findings=[]
    for side,stream in enumerate(rows):
        previous=None;start=0
        for index,row in enumerate(stream+[None]):
            # A standing animation still has a ticking cursor. The complete
            # tuple separates a stopped host clock from an ordinary idle wait.
            key=tuple(row[k] for k in ('slot','move','record','left','pose','x','y','life','reaction','throwphase','captured')) if row else None
            if key!=previous:
                if previous is not None and index-start>=600:
                    first=stream[start]
                    findings.append(dict(side=side,kind='unchanged_actor',start=int(first['tick']),ticks=index-start,
                                         state={k:first[k] for k in ('slot','name','x','y','life','reaction','throwphase','captured')}))
                start=index;previous=key
        for row in stream:
            if float(row['life'])<0 or not 0<=float(row['meter'])<=500:
                findings.append(dict(side=side,kind='resource_bounds',tick=int(row['tick']),life=row['life'],meter=row['meter']))
                break
    return dict(case=path.stem,ticks=min(map(len,rows)),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),findings=findings)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();cases=[inspect(path) for path in sorted(a.directory.glob('*.csv'))]
    report=dict(cases=cases,counts=dict(Counter(f['kind'] for case in cases for f in case['findings'])))
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(len(cases),'traces;',report['counts'])
    for case in cases:
        for f in case['findings']:print(case['case'],f)


if __name__=='__main__':main()
