"""Keep Marie input ordinals and finite team/presentation acceptance work explicit."""
import argparse
from collections import Counter
import json
from pathlib import Path

from eliza_move_coverage import audit, sha
from roster_command_review import classify
from roster_inventory import ROOT, load_table


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--build',type=Path,default=ROOT/'build/marie-accept-c61')
    cli.add_argument('--data',type=Path,default=ROOT/'runtime/data02')
    cli.add_argument('--reports',type=Path,default=ROOT/'build/roster-full61/marie')
    cli.add_argument('--review',type=Path,default=ROOT/'build/roster-first53/review')
    cli.add_argument('--native-panel',type=Path,action='append',default=[])
    cli.add_argument('--comparison',type=Path)
    cli.add_argument('--out',type=Path,required=True)
    args=cli.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    dump=args.build/'skullgirls-foit-dump.exe';table=load_table('marie',dump,args.data)
    cases=[json.loads(v) for v in (args.reports/'inputs.jsonl').read_bytes().splitlines()]
    report=json.loads((args.reports/'report.json').read_bytes())
    residual={r['target']:r for r in classify(args.review,'marie')}
    panels=[json.loads(p.read_bytes()) for p in args.native_panel]
    result=audit(table,cases,report,residual,panels)
    inputs=[Path(__file__),ROOT/'scripts/eliza_move_coverage.py',ROOT/'scripts/roster_command_review.py',
            dump,args.data/'characters-foits.gfs',args.reports/'inputs.jsonl',args.reports/'report.json',
            args.review/'marie/inventory.json',args.review/'marie/queue.jsonl',*args.native_panel]
    if args.comparison:inputs.append(args.comparison)
    result['sources']={str(p):sha(p) for p in inputs}
    result['simulator_sha256']=report['simulator_sha256']
    (args.out/'move-coverage.json').write_text(json.dumps(result,separators=(',',':'))+'\n',encoding='utf-8')
    grades={r['id']:r for r in json.loads(args.comparison.read_bytes())['results']} if args.comparison else {}
    queue=[]
    for r in result['destinations']:
        if not r['positive_display_trials'] or r['immediate_dispatch_unproved']:
            queue.append(dict(group='input-destination',target=r['target'],name=r['name'],route=r['route'],
                         incoming=[[v['source'],v['ordinal']] for v in r['incoming']],next_control=r['next_control']))
    for player in (1,2):
        for right in (False,True):
            for opponent in ('marie','filia'):
                for strength in range(3):
                    name=f'marie.vs-{opponent}.p{player}.bunny-tag-{strength}.{"r" if right else "l"}'
                    grade=grades.get(name)
                    queue.append(dict(group='team-bunny',id=name,player=player,right=right,opponent=opponent,strength=strength,
                        route='tag-out-live-bunny-return-action-recovery',
                        child_fields=grade['status'] if grade else 'measurement pending',
                        status='full stage/team acceptance open',
                        next_control='original regular-tag timing, complete point/body contacts, active/reserve state and recovery'))
    assists=next(m for m in table['moves'] if m['name']=='Assist_Called_DoAction')
    for ordinal,link in enumerate(assists['transitions']):
        queue.append(dict(group='assist-context',source=assists['index'],ordinal=ordinal,target=link['target'],
                          name=table['moves'][link['target']]['name'],
                          next_control='complete legal assist entry, contacts, departure, owner state and restore'))
    for player in (1,2):
        for right in (False,True):
            for seed in (0,1):
                for buttons in range(1,64):
                    queue.append(dict(group='held-intro-presentation',player=player,right=right,seed=seed,buttons=buttons,
                                      next_control='bind selected original body/prop/audio/rendered result to current build'))
    (args.out/'acceptance-queue.jsonl').write_text(''.join(json.dumps(v,separators=(',',':'))+'\n' for v in queue),encoding='utf-8')
    print(result['counts']);print(dict(Counter(v['group'] for v in queue)))


if __name__=='__main__':main()
