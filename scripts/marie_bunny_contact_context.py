"""Record original contact boxes and callback timing without changing selection."""
import argparse
import json
from pathlib import Path

import marie_bunny_team as team


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out',type=Path,required=True)
    cli.add_argument('--solo',action='store_true')
    args=cli.parse_args();base=team.ROOT/'build/marie-accept-c61'
    oracle=team.FastRosterReference(team.ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe',
        base/'skullgirls-foit-dump.exe',team.ROOT/'runtime/data02',team.ROOT/'output/native-compare-deps')
    original_advance=team.Owner.advance;original_contact=oracle.collision.native_contact
    actors,contacts=[],[]
    def actor_view(actor):
        return dict(name=actor.tables.arguments[2],actor=actor.actor,move=actor.current,pose=actor.pose,
                    x=actor.x,y=actor.y,right=actor.right,sign=actor.sign,
                    native_facing=actor.slot(0x17),point=actor.slot(0x1b))
    def advance(actor,keys):
        result=original_advance(actor,keys)
        tick=len(oracle.marie_progress['rows'])
        if 190<=tick<=200:actors.append(dict(tick=tick,**actor_view(actor)))
        return result
    def contact(attacker,defender):
        tick=len(oracle.marie_progress['rows'])
        row=None
        if getattr(attacker,'child',None)==33 and 190<=tick<=200:
            row=dict(tick=tick,source=actor_view(attacker),target=actor_view(defender),
                     attack_local=oracle.collision.geometry(attacker)[0],hurt_local=oracle.collision.geometry(defender)[1],
                     attack_world=oracle.collision.world(attacker,0),hurt_world=oracle.collision.world(defender,1),
                     descriptor=attacker.hit,source_contact=attacker.slot(1),target_incoming=bool(defender.incoming))
        result=original_contact(attacker,defender)
        if row is not None:
            row.update(result=result,source_contact_after=attacker.slot(1),target_incoming_after=bool(defender.incoming))
            contacts.append(row)
        return result
    team.Owner.advance=advance;oracle.collision.native_contact=contact
    try:
        if args.solo:
            import marie_bunny_solo as solo
            measured=solo.measure(oracle,1,False,'marie',2)
        else:measured=team.measure(oracle,1,False,'marie',2)
    finally:
        team.Owner.advance=original_advance;oracle.collision.native_contact=original_contact
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(dict(scope='diagnostic original box and contact context',
        script_sha256=team.sha(__file__),id=measured['id'],actors=actors,contacts=contacts),separators=(',',':'))+'\n',encoding='utf-8')
    print(measured['id'],[(r['tick'],r['result']) for r in contacts])


if __name__=='__main__':main()
