"""Original legal Gigan Laser controls for Marie's mirrored default-test blocker."""
import argparse
import importlib
import json
from pathlib import Path

from roster_inventory import ROOT
from filia_inventory import mirror

runner=importlib.import_module('compare-roster')


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out',type=Path,default=ROOT/'build/marie-default-c63/native-controls.json')
    args=cli.parse_args()
    exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe'
    dump=ROOT/'build/roster-c63/skullgirls-foit-dump.exe';data=ROOT/'runtime/data02';modules=ROOT/'output/native-compare-deps'
    settings=argparse.Namespace(exe=exe,data=data,modules=modules,fast=True)
    deps=lambda:{**runner.dependencies(settings,dump,'marie'),Path(__file__).name:runner.filia.digest(Path(__file__))}
    before=deps();runner.init_oracle(exe,dump,data,modules,True);oracle=runner.oracle
    tables=(oracle.table('marie'),oracle.table('parasoul'))
    for table in tables:table.supported=range(len(table.moves))
    results=[];selections=[]
    ordinary_participants=oracle.collision.participants
    def participants(*args):
        points=ordinary_participants(*args);point=points[0];ordinary_select=point.select
        def select():
            record=ordinary_select();selections.append(point.current);return record
        point.select=select
        return points
    oracle.collision.participants=participants
    for right in (True,False):
        for move,gap,key in ((166,550,257),(167,850,513)):
            oracle.collision.sides=tables;oracle.collision.meter=(500,500)
            selections.clear()
            oracle.native.put(0xc5efe4,'I',0)
            masks=[0]*4+[4,5,key]+[0]*613
            if not right:masks=list(map(mirror,masks))
            rows=[];reason=None
            try:rows.extend(oracle.run(masks,right=right,x=700 if right else 1000,gap=gap,p2_inputs=[0]*len(masks)))
            except Exception as exc:reason=type(exc).__name__+': '+str(exc)
            confirmed=(not reason and len(rows)==len(masks) and move in selections and rows[6]['move']==168 and
                       any(r['hits']>0 for r in rows) and rows[-1]['move']==21)
            record=dict(move=move,name=tables[0].moves[move]['name'],right=right,gap=gap,x=700 if right else 1000,
                        keys=masks,rows=rows,selections=list(selections),
                        status='confirmed' if confirmed else 'unsupported' if reason else 'unreached',reason=reason)
            results.append(record)
            print(move,right,record['status'],reason,'hits',rows[-1]['hits'] if rows else None,
                  'life',rows[-1]['p2_life'] if rows else None,flush=True)
    if before!=deps():raise RuntimeError('Original control inputs changed during measurement')
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_bytes(runner.encode(dict(sources=before,results=results)))
    return int(any(r['status']!='confirmed' for r in results))


if __name__=='__main__':raise SystemExit(main())
