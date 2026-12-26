"""Three real team actors, repeated original tags, and visible bike clocks."""
import argparse
from copy import copy
from pathlib import Path
import parasoul_tag_contacts as contacts
import parasoul_regular_tags as clocks
import team_native_three as stage
from filia_reference import _Viewport,UnsupportedTransition
from roster_fast import FastRosterReference
from roster_inventory import ROOT
from roster_reserve_tools import runner
import roster_spawn_scene as children


class Actor(contacts.Actor):
    def apply_frame(self,frame,*,variant=False):
        # The bike has no hit but is an authored part of the departure.
        if self.tables.arguments[2]=='parasoul':
            for spawn in frame['spawns']:
                if spawn['child']==2 and spawn['child'] in self.tables.visual:self.objects.spawn(self,spawn)
        return super().apply_frame(frame,variant=variant)


def keys(rapid):
    result=[0]*750
    for tick,mask in ((30,288),(250,576),(500,288)):result[tick]=mask
    if rapid:
        for tick in (45,65,85,105,125,145,165,185,205):result[tick]=576
    return result


def measure(oracle,player,right,first,rapid):
    names=(first,'filia' if first=='parasoul' else 'parasoul',first)
    tables=[oracle.table(n) for n in (*names,'filia')]
    for t in tables:t.supported=range(len(t.moves))
    n=oracle.native;scene=oracle.collision;n.put(0xc5efe4,'I',1);x=1200 if right else 2550;gap=1600;actors=[]
    for i,t in enumerate(tables):
        machine=copy(n);machine.entity+=i*0x20000
        a=Actor(machine,t,right if i<3 else not right,x if i<3 else x+(gap if right else -gap),gap,500)
        ids={m['name']:m['index'] for m in t.moves}
        a.configure(i if i<3 else 0,False,ids['Offscreen_Idle'] if 0<i<3 else t.stand,player if i<3 else 3-player)
        a.set(0x42,300 if i in (0,3) else 0);a.body=None;a.events=[];a.event_tick=-1;actors.append(a)
    team={i:a for i,a in enumerate(actors[:3])};enemy=actors[3]
    if not hasattr(oracle,'three_child_decks'):
        n.cpu.mem_map(children.BASE,children.entities.STRIDE*2*children.LIMIT);oracle.three_child_decks={}
    created=[]
    for a in team.values():
        pair=(a,enemy) if player==1 else (enemy,a)
        a.objects=children._Objects(scene,pair,player-1,oracle.three_child_decks,{'seeded'})
        a.objects.created=created;a.objects.entry=a.current;n.put(a.actor+0x2d8,'I',enemy.actor)
    enemy.objects=children._Objects(scene,(team[0],enemy) if player==1 else (enemy,team[0]),2-player,oracle.three_child_decks,{'seeded'})
    n.put(enemy.actor+0x2d8,'I',team[0].actor)
    view=_Viewport(team[0])
    for a in actors:a.viewport=view
    view.pair(*((team[0],enemy) if player==1 else (enemy,team[0])),True)
    for a in (team[1],team[2]):
        a.inputs,a.samples=team[0].inputs,team[0].samples;a.point=team[0].actor
        n.put(a.actor+0x3b4,'4I',a.inputs,a.inputs+len(a.samples),a.inputs+len(a.samples),63)
    active,order=0,[0,1,2];rows=[];handoffs=[];strikes=[];consumed={}
    for tick,mask in enumerate(keys(rapid)):
        point=team[active];bounds=clocks.update_viewport(point,enemy,player)
        for a in actors:a.event_tick=tick
        frozen={a.actor:a.slot(0x34)>0 for a in actors}
        point.sample(mask);latch=0
        for slot in order[1:]:
            a=team[slot];a.last_keys=point.last_keys;a.enemy_x=enemy.x;a.set(0x95,latch)
            view.actor(view.rider,player-1,a.x,a.y,a.right,a.fighter['camera_bounds']);a.set(0xd,view.edge(view.rider))
            if frozen[a.actor]:contacts.frozen_sampled(a)
            else:a.begin();a.advance(None)
            latch=a.slot(0x95)
        point.enemy_x=enemy.x;enemy.enemy_x=point.x;point.set(0x95,latch)
        if frozen[point.actor]:contacts.frozen_sampled(point)
        else:point.begin();point.advance(None)
        enemy_mask=8 if tick in (60,280,530) else 0
        if frozen[enemy.actor]:scene.freeze(enemy,enemy_mask)
        else:enemy.advance(enemy_mask)
        for a in actors:clocks.stage_meter(n,a.actor)
        stage.publish(n,team,active,enemy,player,order)
        request=int(point.slot(0x93))
        if request:
            target=order[abs(request)]
            receipt=stage.regular_tag(team,enemy,player,active,target,order);handoffs.append(dict(tick=tick,**receipt))
            order=receipt['order'];active=target;point=team[active]
        if not frozen[point.actor]:scene.push_force(point,enemy)
        if not frozen[enemy.actor]:scene.push_force(enemy,point)
        scene.tick_stun(point);scene.tick_stun(enemy);scene.separate(*((point,enemy) if player==1 else (enemy,point)))
        for a in actors:a.objects.frozen=frozen[a.actor];a.objects.served=False;a.objects.pending=();a.objects.advance()
        for slot,a in team.items():
            m=a.objects;before=(m.hits,m.blocks);m.contacts()
            if a.hit and a.eligible() and consumed.get(a.actor)!=a.stamp and not frozen[a.actor]:
                hit=m.point_contact(scene.native_contact)
                if hit=='capture':raise UnsupportedTransition('unmodeled three-member capture')
                if hit is not None:consumed[a.actor]=a.stamp;strikes.append(dict(tick=tick,slot=slot,kind='point',blocked=hit))
            if m.pending:raise UnsupportedTransition('unserved three-member child')
            if before!=(m.hits,m.blocks):strikes.append(dict(tick=tick,slot=slot,kind='child',hits=m.hits,blocks=m.blocks))
        def state(a):
            return dict(move=a.current,pose=a.pose,record=stage.two._read(n,a.actor+0x3a4,'i'),left=stage.two._read(n,a.actor+0x3a8,'i'),
                        role=a.slot(0x1b),rank=a.slot(0x1a),meter=a.slot(0x42),x=a.x,y=a.y,vx=a.slot(0x9e),vy=a.slot(0x9f),facing=int(a.right))
        rows.append(dict(tick=tick,active=active,bodies=[state(team[i]) for i in range(3)],enemy=state(enemy),
                         bikes=[dict(slot=i,move=c.current,pose=c.pose,x=c.x,y=c.y,facing=int(c.right)) for i,a in team.items() for c in a.objects.live if c.child==2 and names[i]=='parasoul'],bounds=bounds))
    return dict(id=f'{first}.p{player}.{"r" if right else "l"}.{"rapid" if rapid else "settled"}',names=names,player=player,right=right,rapid=rapid,
                keys=keys(rapid),handoffs=handoffs,contacts=strikes,rows=rows,events=[a.events for a in team.values()])


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--limit',type=int);a=p.parse_args()
    a.exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe';a.data=ROOT/'runtime/data02';a.modules=ROOT/'output/native-compare-deps';a.fast=True
    dump=ROOT/'build/roster-c61/skullgirls-foit-dump.exe'
    def deps():return {**runner.dependencies(a,dump),**{Path(f).name:runner.filia.digest(Path(f)) for f in (__file__,stage.__file__,stage.two.__file__,clocks.__file__,contacts.__file__,children.__file__,children.entities.__file__,ROOT/'scripts/parasoul_live_stunts.py',ROOT/'scripts/roster_team.py',ROOT/'scripts/filia_team.py')}}
    sources=deps();o=FastRosterReference(a.exe,dump,a.data,a.modules);o.native.set_floor(64)
    matrix=[(p,r,f,q) for p in (1,2) for r in (False,True) for f in ('parasoul','filia') for q in (False,True)][:a.limit]
    a.out.mkdir(parents=True,exist_ok=True);results=[]
    for case in matrix:
        result=measure(o,*case);results.append(result);(a.out/(result['id']+'.json')).write_bytes(runner.encode(result));print(result['id'],[(h['tick'],h['old_slot'],h['new_slot']) for h in result['handoffs']],flush=True)
    if deps()!=sources:raise RuntimeError('three-member native dependencies changed')
    (a.out/'report.json').write_bytes(runner.encode(dict(scope='three actual actors and original tag handoffs',sources=sources,results=results)))
if __name__=='__main__':main()
