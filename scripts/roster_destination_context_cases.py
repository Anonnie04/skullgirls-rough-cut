"""Build legal neutral-start guard and split-button kara input streams."""
import argparse,json
from pathlib import Path
from roster_inventory import ROOT,CHARACTERS
from roster_scenarios import _stream,_visible
from filia_inventory import _reads_input


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--kind',choices=('guards','kara','movement','hype','star','charge'),required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    ledger=json.loads((ROOT/'build/destination-completion/progress-ledger.json').read_bytes())['destinations']
    for name in CHARACTERS:
        resource_character={'hype':'beowulf','star':'annie','charge':'squigly'}.get(a.kind)
        if resource_character and name!=resource_character:continue
        cases=[]
        table=json.loads((ROOT/'build/destination-audit/tables'/f'{name}.json').read_bytes())
        if a.kind=='charge':
            def charged(button,cancel):return [4,6,2|button]+[button]*180+[button|cancel]+[0]*100
            def emit(target,keys,gap):
                cases.append(dict(id=f'squigly.charged.{target}.{len(cases)}',character=name,opponent=name,
                    player=1,facing_right=True,frames=[[key,0] for key in keys],gap=gap,meter=[500,500],
                    primary_target=target,expected_move=_visible(table['moves'],target),
                    category='earned-charge',intent='move',requires=''))
            for button,cancel,quick,forward,back in ((16,32,220,226,229),(128,256,168,174,177)):
                for direction,target in ((2,forward),(1,back)):
                    for held in (20,60):
                        keys=[0]*4+[4,6,2|button]+[button]*180+[button|direction]*held+[button]*8+[0]*140
                        emit(target,keys,1000)
                prefix=[0]*4+charged(button,cancel)
                for delay in (4,6,10,14):
                    emit(quick,prefix+[16]+[0]*delay+[96 if button==16 else 384]+[0]*180,95)
            edge=next(l for m in table['moves'] for l in m['transitions'] if l['target']==289)
            taunt=next(l for m in table['moves'] for l in m['transitions'] if l['target']==281)
            for kind in (1,2,3):
                prefix=[0]*4+(charged(16,32) if kind&1 else [])+(charged(128,256) if kind&2 else [])
                # The original link requires bit 30, earned by completing
                # Squigly's taunt, in addition to either stance charge.
                prefix+=_stream(taunt['condition'])+[0]*240
                for gap in (95,1000):emit(289,prefix+_stream(edge['condition'])+[0]*300,gap)
        if a.kind=='star' and name=='annie':
            install=[0]*4+[4,0,388]+[0]*300
            for target in (68,188,189,190,213,214,238,239):
                edge=next(l for m in table['moves'] for l in m['transitions'] if l['target']==target)
                command=_stream(edge['condition'])
                air=target in (68,188,189,190,214,239)
                for wait in ((1,3,7,12) if target in (213,214) else (0,8,20)):
                    prefix=install+([8]*4+[0]*8 if air else [])
                    prefix+=([16] if target in (213,214) else [])+[0]*wait
                    keys=prefix+command+[0]*180
                    cases.append(dict(id=f'annie.star.{target}.{wait}',character=name,opponent=name,
                        player=1,facing_right=True,frames=[[key,0] for key in keys],gap=1000,meter=[500,500],
                        primary_target=target,expected_move=_visible(table['moves'],target),
                        category='earned-star-power',intent='move',requires=''))
        if a.kind=='hype' and name=='beowulf':
            selected={}
            source=ROOT/'build/destination-completion/sequences-rest/beowulf/inputs.jsonl'
            for c in map(json.loads,source.read_bytes().splitlines()):
                target=c['primary_target'];move=table['moves'][target]['name']
                if 'EX_' not in move and move!='GrabMode_Double_Headbutt':continue
                if selected.get(target,0)>=3:continue
                selected[target]=selected.get(target,0)+1
                # Original s.LP -> held LP earns 1/35 Hype per tick and
                # caps at three. Release and recover before the saved grab.
                side=c['player']-1
                prefix=[[0,0] for _ in range(264)]
                for f in prefix[4:184]:f[side]=16
                cases.append(dict(c,id=c['id']+'.earned-hype',frames=prefix+c['frames'],
                                  category='earned-hype',hype_hold=180,prefix_case=c['id']))
        if a.kind=='movement':
            # DashJumpStart is an immediate dispatcher, so it never appears
            # as a post-tick source in the ordinary follow-up prefix search.
            target=next((m['index'] for m in table['moves'] if m['name']=='Jump_Start_Dash_F'),None)
            if target is not None:
                for dash in ([2,0,2],[48]):
                    for delay in (0,1,2,4,8,16):
                        keys=[0]*4+dash+[2]*delay+[10]*8+[0]*150
                        cases.append(dict(id=f'{name}.movement.dash-jump.{len(cases)}',character=name,opponent=name,
                            player=1,facing_right=True,frames=[[key,0] for key in keys],gap=1000,meter=[500,500],
                            primary_target=target,expected_move=_visible(table['moves'],target),
                            category='dash-jump',intent='move',requires=''))
            if name=='painwheel':
                target=next(m['index'] for m in table['moves'] if m['name']=='FlyingNormals')
                for wait in (8,16,24,32,48):
                    for button in (16,32,64,128,256,512):
                        keys=[0]*4+[8]*4+[0]*4+[4,5,129]+[0]*wait+[button]+[0]*150
                        cases.append(dict(id=f'{name}.movement.flying-normal.{len(cases)}',character=name,opponent=name,
                            player=1,facing_right=True,frames=[[key,0] for key in keys],gap=1000,meter=[500,500],
                            primary_target=target,expected_move=_visible(table['moves'],target),
                            category='flight-normal',intent='move',requires=''))
        if a.kind=='guards':
            original=map(json.loads,(ROOT/'build/roster-full64'/name/'inputs.jsonl').read_bytes().splitlines())
            for c in original:
                if c['category']!='block' or c['opponent']!=name:continue
                move=table['moves'][c['primary_target']]['name']
                if not move.startswith(('s.','c.')):continue
                side=c['player']-1;back=2 if c['facing_right'] else 1
                frames=[list(f) for f in c['frames']]
                for f in frames:f[1-side]=4|back
                cases.append(dict(c,id=c['id']+'.crouch-guard',frames=frames,category='guard-context'))
        elif a.kind=='kara':
            targets={x['target'] for x in ledger if x['character']==name and
                     x['disposition']=='unverified' and 'Kara' in x['name']}
            seen=set()
            for move in table['moves']:
                for edge in move['transitions']:
                    target=edge['target']
                    if target not in targets or not _reads_input(edge['condition']):continue
                    command=_stream(edge['condition'])
                    if not command:continue
                    canonical=tuple([0]*8+command+[0]*150)
                    if canonical not in seen:
                        seen.add(canonical)
                        cases.append(dict(id=f'{name}.kara.{target}.{len(cases)}',character=name,opponent=name,
                            player=1,facing_right=True,frames=[[key,0] for key in canonical],gap=1250,
                            meter=[500,500],source=move['index'],primary_target=target,
                            expected_move=_visible(table['moves'],target),category='authored-kara',intent='move',requires=''))
                    chord=command[-1]&1008
                    buttons=[b for b in (16,32,64,128,256,512) if chord&b]
                    if len(buttons)<2:continue
                    for first in buttons:
                        for delay in (1,2):
                            keys=[0]*8+command[:-1]+[(command[-1]&15)|first]*delay+[command[-1]]+[0]*150
                            signature=tuple(keys)
                            if signature in seen:continue
                            seen.add(signature)
                            # Whiff space isolates the authored entry from
                            # capture/contact subsystems; the full timeline
                            # still has to match the original and rollback.
                            ident=f'{name}.kara.{target}.{len(cases)}'
                            cases.append(dict(id=ident,character=name,opponent=name,player=1,facing_right=True,
                                frames=[[key,0] for key in keys],gap=1250,meter=[500,500],source=move['index'],
                                primary_target=target,expected_move=_visible(table['moves'],target),
                                category='split-button-kara',intent='move',requires=''))
        folder=a.out/name;folder.mkdir(parents=True,exist_ok=True)
        (folder/'inputs.jsonl').write_text(''.join(json.dumps(c)+'\n' for c in cases))
        print(name,len(cases))


if __name__=='__main__':main()
