"""Original two-body tag timelines with active-pair separation and contact."""
import argparse
from copy import copy
import json
from pathlib import Path

import parasoul_regular_tags as clocks
from filia_reference import _Viewport, UnsupportedTransition
from original_camera import OriginalCamera
from roster_fast import FastRosterReference
from roster_inventory import ROOT
from roster_reserve_tools import runner
import roster_spawn_scene as children
import team_native_handoff


class Actor(clocks.Actor):
    def apply_frame(self,frame,*,variant=False):
        if not self.repeat:
            self.events.extend(dict(tick=self.event_tick,kind='sound',id=i,move=self.current) for i in frame['sounds'])
        self.events.extend(dict(tick=self.event_tick,kind='spawn',id=s['child'],move=self.current) for s in frame['spawns'])
        return super().apply_frame(frame,variant=variant)

    def apply_record(self,record):
        result=super().apply_record(record)
        # 0049B283 emits each enabled frame/variant's sounds. Only after
        # that complete loop does 0049B650 read this actor's shared FX 6B.
        effect=int(self.slot(0x6b))
        if effect:self.events.append(dict(tick=self.event_tick,kind='effect',id=effect-1000 if effect>1000 else effect,move=self.current))
        return result


def enemy_keys(tick,control,right):
    if control=='whiff':return clocks.enemy_keys(tick)
    if control=='return-hit' and 150<=tick<290:return 1 if right else 2
    return 0


def frozen_sampled(point):
    """The existing original hitstop pass, after the shared input sample."""
    from unicorn.x86_const import UC_X86_REG_ECX,UC_X86_REG_ESI,UC_X86_REG_XMM1,UC_X86_REG_XMM2
    point.begin();point.scan(0x49876d,0x498ab1)
    cpu=point.native.cpu;cpu.reg_write(UC_X86_REG_ESI,point.actor);cpu.reg_write(UC_X86_REG_ECX,1)
    cpu.reg_write(UC_X86_REG_XMM1,0);cpu.reg_write(UC_X86_REG_XMM2,0x3f800000)
    point.scan(0x499a61,0x499ab2);point.tick_children()


def measure(oracle,player,right,first,control):
    names=(first,'filia' if first=='parasoul' else 'parasoul')
    tables=[oracle.table(name) for name in (*names,'filia')]
    for t in tables:t.supported=range(len(t.moves))
    n=oracle.native;scene=oracle.collision;n.put(0xc5efe4,'I',1)
    x=1200 if right else 2550;gap=1600 if control=='whiff' else 300;actors=[]
    for i,table in enumerate(tables):
        machine=copy(n);machine.entity+=i*0x20000
        actor=Actor(machine,table,right if i<2 else not right,
                           x if i<2 else x+(gap if right else -gap),gap,500)
        ids={m['name']:m['index'] for m in table.moves}
        actor.configure(int(i==1),False,ids['Offscreen_Idle'] if i==1 else table.stand,
                        player if i<2 else 3-player)
        actor.set(0x42,300 if i==0 else 0 if i==1 else 300);actor.body=None;actor.events=[];actor.event_tick=-1;actors.append(actor)
    a,b,enemy=actors
    if not hasattr(oracle,'contact_child_decks'):
        n.cpu.mem_map(children.BASE,children.entities.STRIDE*2*children.LIMIT)
        oracle.contact_child_decks={}
    for actor in actors:
        pair=(actor,enemy) if player==1 else (enemy,actor)
        actor.objects=children._Objects(scene,pair,player-1,oracle.contact_child_decks,{'seeded'})
    for actor in (a,b):n.put(actor.actor+0x2d8,'I',enemy.actor)
    n.put(enemy.actor+0x2d8,'I',a.actor);b.point=a.actor
    a.viewport=b.viewport=enemy.viewport=view=_Viewport(a)
    view.pair(*((a,enemy) if player==1 else (enemy,a)),True)
    b.inputs,b.samples=a.inputs,a.samples
    n.put(b.actor+0x3b4,'4I',a.inputs,a.inputs+len(a.samples),a.inputs+len(a.samples),63)
    active,reserve,slot,order=a,b,0,[0,1,2];rows=[];handoffs=[];contacts=[];consumed={}
    for tick,mask in enumerate(clocks.keys()):
        enemy_mask=enemy_keys(tick,control,right)
        for actor in actors:actor.event_tick=tick
        bounds=clocks.update_viewport(active,enemy,player)
        view.actor(view.rider,player-1,reserve.x,reserve.y,reserve.right,reserve.fighter['camera_bounds'])
        reserve.set(0xd,view.edge(view.rider))
        for actor in (a,b):actor.enemy_x=enemy.x;actor.set(8,int(enemy.threat))
        enemy.enemy_x=active.x;enemy.set(8,int(active.threat))
        frozen={p.actor:p.slot(0x34)>0 for p in actors}
        for actor in actors:
            actor.objects.frozen=frozen[actor.actor];actor.objects.served=False;actor.objects.pending=()
        active.sample(mask);reserve.last_keys=active.last_keys
        reserve.set(0x95,0)
        if frozen[reserve.actor]:frozen_sampled(reserve)
        else:reserve.begin();reserve.advance(None)
        active.set(0x95,reserve.slot(0x95))
        if frozen[active.actor]:frozen_sampled(active)
        else:active.begin();active.advance(None)
        if frozen[enemy.actor]:scene.freeze(enemy,enemy_mask)
        else:enemy.advance(enemy_mask)
        for actor in actors:clocks.stage_meter(n,actor.actor)
        clocks.publish(n,active,reserve,enemy,player,slot,order)
        request=active.slot(0x93)
        if request:
            receipt=team_native_handoff.regular_tag(reserve,active,enemy,player,slot,1-slot,order=order)
            handoffs.append(dict(tick=tick,**receipt));order=receipt['order'];slot=1-slot;active,reserve=reserve,active
        if not frozen[active.actor]:scene.push_force(active,enemy)
        if not frozen[enemy.actor]:scene.push_force(enemy,active)
        scene.tick_stun(active);scene.tick_stun(enemy)
        scene.separate(*((active,enemy) if player==1 else (enemy,active)))
        for actor in actors:actor.objects.advance()
        for actor in (a,b):
            manager=actor.objects;prior=(manager.hits,manager.blocks);manager.contacts()
            if actor.hit and actor.eligible() and consumed.get(actor.actor)!=actor.stamp and not frozen[actor.actor]:
                result=manager.point_contact(scene.native_contact)
                if result=='capture':raise UnsupportedTransition(f'point tag capture at {tick}')
                if result is not None:
                    consumed[actor.actor]=actor.stamp;contacts.append(dict(tick=tick,source=names[actors.index(actor)],kind='point',blocked=result))
            if manager.pending:raise UnsupportedTransition(f'unserved child contact at {tick}')
            if prior!=(manager.hits,manager.blocks):contacts.append(dict(tick=tick,source=names[actors.index(actor)],kind='child',hits=manager.hits,blocks=manager.blocks))
        def snapshot(actor):
            return dict(move=actor.current,pose=actor.pose,record=team_native_handoff._read(n,actor.actor+0x3a4,'i'),
                        left=team_native_handoff._read(n,actor.actor+0x3a8,'i'),role=actor.slot(0x1b),
                        meter=actor.slot(0x42),life=actor.slot(0x40),stop=actor.slot(0x34),stun=actor.slot(0x35),
                        hits=actor.slot(1),blocks=actor.slot(2),contacts=actor.slot(3),
                        holding=int(bool(actor.holding)),x=actor.x,y=actor.y,vx=actor.slot(0x9e),vy=actor.slot(0x9f),facing=int(actor.right))
        rows.append(dict(tick=tick,active=slot,bodies=[snapshot(a),snapshot(b)],enemy=snapshot(enemy),
                         children=[[(c.child,c.current,c.pose,c.x,c.y,c.slot(0x34)) for c in actor.objects.live] for actor in (a,b)],bounds=bounds))
    return dict(id=f'{first}.p{player}.{"r" if right else "l"}.{control}',names=names,player=player,right=right,
                control=control,gap=gap,keys=clocks.keys(),enemy_keys=[enemy_keys(t,control,right) for t in range(500)],
                handoffs=handoffs,contacts=contacts,rows=rows,events=[actor.events for actor in (a,b)],active_pair_separation=True)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--limit',type=int)
    p.add_argument('--build',type=Path,default=ROOT/'build/roster-c61');a=p.parse_args()
    a.exe=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe';a.data=ROOT/'runtime/data02';a.modules=ROOT/'output/native-compare-deps';a.fast=True
    dump=a.build/'skullgirls-foit-dump.exe'
    def deps():return {**runner.dependencies(a,dump),**{Path(f).name:runner.filia.digest(Path(f)) for f in (__file__,clocks.__file__,children.__file__,children.entities.__file__,team_native_handoff.__file__,ROOT/'scripts/parasoul_live_stunts.py',ROOT/'scripts/roster_team.py',ROOT/'scripts/filia_team.py')}}
    sources=deps();oracle=FastRosterReference(a.exe,dump,a.data,a.modules);oracle.native.set_floor(64)
    matrix=[(p,r,f,c) for p in (1,2) for r in (False,True) for f in ('parasoul','filia') for c in (('hit','whiff','return-hit') if f=='filia' else ('hit','whiff'))][:a.limit]
    a.out.mkdir(parents=True,exist_ok=True);results=[]
    for args in matrix:
        result=measure(oracle,*args);results.append(result);(a.out/(result['id']+'.json')).write_bytes(runner.encode(result))
        print(result['id'],result['contacts'],'life',result['rows'][-1]['enemy']['life'],flush=True)
    if deps()!=sources:raise RuntimeError('original fixture dependency changed')
    (a.out/'report.json').write_bytes(runner.encode(dict(scope='two-member tags with original active-pair separation and contacts',sources=sources,results=results)))
if __name__=='__main__':main()
