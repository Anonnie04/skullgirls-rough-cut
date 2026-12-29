"""Original unopposed regular-tag clocks with persistent point/reserve identities."""
import argparse
from copy import copy
import json
from pathlib import Path

from filia_inventory import MP, MK
from filia_reference import _Trial, _Viewport, UnsupportedTransition
from original_camera import OriginalCamera
from roster_fast import FastRosterReference
from roster_team import Reserve
from roster_inventory import ROOT
from roster_reserve_tools import runner
import team_native_handoff
import roster_spawn_scene as children
from parasoul_live_stunts import update_viewport, stage_meter


class Actor(Reserve):
    def apply_record(self, record):
        # FUN_004981D0 refreshes all four camera limits before every
        # authored record, including the immediate records of an arrival.
        # The ordinary point probe only needs horizontal limits; tag
        # scripts also read the viewport's upper (11) and lower (12) edge.
        view = self.viewport
        left, right, bottom, top = view.get(view.base + 0x23c, "4f")
        for slot, value in ((0xf,left),(0x10,right),(0x11,top),(0x12,bottom)):
            self.set(slot,value)
        return super().apply_record(record)

    def advance(self, keys):
        # Original 0049C840 reads this actor's A2 collision enable. The
        # ordinary paired point adapter always enables the flat floor;
        # offscreen records explicitly turn it off before teleporting.
        step = self.native.step
        def authored_step(*args, **kwargs):
            kwargs.setdefault("collide", bool(self.slot(0xa2)))
            return step(*args, **kwargs)
        self.native.step = authored_step
        try:
            return super().advance(keys)
        finally:
            self.native.step = step

    def apply_frame(self, frame, *, variant=False):
        for spawn in frame["spawns"]:
            if spawn["child"] not in self.tables.visual or any(e[4][0] not in (1,32) for e in spawn["script"]):
                self.objects.spawn(self,spawn)
        if not variant and frame["sprites"][1] == 1:
            self.pose = 1
        _Trial.apply_frame(self, dict(frame, spawns=[]), variant=variant)


def publish(n, active, reserve, enemy, player, slot, order):
    """Original post-actor stage fields for this two-member team."""
    from unicorn.x86_const import (UC_X86_REG_EBP,UC_X86_REG_ESP,UC_X86_REG_EDI,
                                   UC_X86_REG_ESI,UC_X86_REG_ECX,UC_X86_REG_XMM2,UC_X86_REG_XMM3)
    cpu=n.cpu; raw=getattr(cpu,"cpu",cpu); saved=raw.context_save(); stage=0x20a2000
    offset=(player-1)*3
    members=[0]*6; members[offset+slot]=active.actor;members[offset+1-slot]=reserve.actor;members[3-offset]=enemy.actor
    indices=list(range(6));indices[offset:offset+3]=[offset+i for i in order]
    try:
        n.put(stage+0x19c,"6I",*indices);n.put(stage+0x1d4,"6I",*members)
        for displacement,value,fmt in ((0x124,offset,"I"),(0x120,active.actor,"I"),
                (0x158,int(active.x),"i"),(0x144,int(active.y+n.floor),"i"),
                (0x130,0,"I"),(0x160,0x101,"H"),(0x140,0,"H"),(0x13c,0,"H")):
            n.put(n.stack-displacement,fmt,value)
        n.put(0xc6e108,"I",OriginalCamera.hash("SnapoutLockTimeOK"))
        cpu.reg_write(UC_X86_REG_EBP,n.stack);cpu.reg_write(UC_X86_REG_ESP,n.stack-0x800)
        cpu.reg_write(UC_X86_REG_EDI,stage);cpu.reg_write(UC_X86_REG_ESI,offset)
        cpu.reg_write(UC_X86_REG_XMM2,int.from_bytes(bytes(cpu.mem_read(active.actor+0xe0,4)),"little"))
        cpu.reg_write(UC_X86_REG_XMM3,0)
        n.run(0x58ce82,0x58d05a)
        cpu.reg_write(UC_X86_REG_ESI,active.actor);cpu.reg_write(UC_X86_REG_ECX,int(active.slot(0x22)))
        n.run(0x58d0cb,0x58d231)
        n.run(0x58d42d,0x58d4ad)
    finally:raw.context_restore(saved)


def keys():
    return [0]*30+[MP|MK]+[0]*219+[MP|MK]+[0]*249


def enemy_keys(tick):
    return 8 if tick in (60,280) else 0


def measure(oracle, player, right, first, *, teammate=None, masks=None, gap=1600, separate=False):
    names=(first,teammate or ("filia" if first=="parasoul" else "parasoul"))
    tables=[oracle.table(name) for name in (*names,"filia")]
    for t in tables:t.supported=range(len(t.moves))
    n=oracle.native;n.put(0xc5efe4,"I",1);x=1200 if right else 2550
    actors=[]
    for i,table in enumerate(tables):
        machine=copy(n);machine.entity+=i*0x20000
        actor=Actor(machine,table,right if i<2 else not right,x if i<2 else x+(gap if right else -gap),gap,500)
        ids={m["name"]:m["index"] for m in table.moves}
        actor.configure(0 if i!=1 else 1,False,ids["Offscreen_Idle"] if i==1 else table.stand,
                        player if i<2 else 3-player)
        actor.set(0x42,300 if i==0 else 0 if i==1 else 500)
        actors.append(actor)
    a,b,enemy=actors
    # 0069DD30 mutates an actor's dynamic category vectors. Supply only
    # their storage, as in the paired fixture, and execute the real native
    # callbacks for incoming Marie/Annie records.
    tagged=[actor for actor in actors if actor.tables.arguments[2] in ("marie","annie")]
    if tagged:
        import struct
        from functools import partial
        import roster_categories as categories
        image,head,count=categories._registry({actor.actor:actor.tables.definitions for actor in tagged})
        base=a.tables.allocate(len(image));relocated=bytearray(image)
        for offset,(word,) in enumerate(struct.iter_unpack("<I",image)):
            if categories.BASE<=word<=categories.BASE+len(image):
                struct.pack_into("<I",relocated,offset*4,base+word-categories.BASE)
        n.cpu.mem_write(base,bytes(relocated));n.put(0xc60314,"II",base+head-categories.BASE,count)
        for actor in tagged:actor.dispatch=partial(categories._dispatch,actor)
    if not hasattr(oracle,"regular_child_decks"):
        n.cpu.mem_map(children.BASE,children.entities.STRIDE*2*children.LIMIT)
        oracle.regular_child_decks={}
    for actor in actors:
        pair=(actor,enemy) if player==1 else (enemy,actor)
        actor.objects=children._Objects(oracle.collision,pair,player-1,oracle.regular_child_decks,{"seeded"})
    for actor in (a,b):n.put(actor.actor+0x2d8,"I",enemy.actor)
    n.put(enemy.actor+0x2d8,"I",a.actor);b.point=a.actor
    a.viewport=b.viewport=enemy.viewport=view=_Viewport(a)
    view.pair(*((a,enemy) if player==1 else (enemy,a)),True)
    b.inputs,b.samples=a.inputs,a.samples
    n.put(b.actor+0x3b4,"4I",a.inputs,a.inputs+len(a.samples),a.inputs+len(a.samples),63)
    active,reserve,slot,order=a,b,0,[0,1,2];rows=[];handoffs=[]
    for actor in actors:actor.body=oracle.collision.body(actor)
    masks=keys() if masks is None else masks
    for tick,mask in enumerate(masks):
        bounds=update_viewport(active,enemy,player)
        view.actor(view.rider,player-1,reserve.x,reserve.y,reserve.right,reserve.fighter["camera_bounds"])
        reserve.set(0xd,view.edge(view.rider))
        active.sample(mask);reserve.last_keys=active.last_keys
        reserve.set(0x95,0);reserve.begin();reserve.advance(None);latch=reserve.slot(0x95)
        active.set(0x95,latch);active.begin();active.advance(None);enemy.advance(enemy_keys(tick))
        for actor in actors:stage_meter(n,actor.actor)
        publish(n,active,reserve,enemy,player,slot,order)
        request=active.slot(0x93)
        if request:
            receipt=team_native_handoff.regular_tag(reserve,active,enemy,player,slot,1-slot,order=order)
            handoffs.append(dict(tick=tick,**receipt));order=receipt["order"];slot=1-slot;active,reserve=reserve,active
        for actor in actors:actor.objects.advance()
        if separate:
            # The existing paired adapter executes FUN_0049D2B0 followed
            # by the original 0049C7B0 movement/camera commit.
            oracle.collision.separate(active,enemy)
            reserve.body=oracle.collision.body(reserve)
        # Confirm this is actually an unopposed clock fixture. Use the
        # original rectangle transform on every eligible attack, including
        # Parasoul's striking umbrella child; do not infer a whiff from gap.
        overlap=lambda u,v: min(u[0],v[0])>=max(u[1],v[1]) and max(u[2],v[2])<=min(u[3],v[3])
        hurt=oracle.collision.world(enemy,1)
        sources=[a,b,*a.objects.live,*b.objects.live]
        for source in sources:
            if source.hit and source.eligible() and any(overlap(u,v) for u in oracle.collision.world(source,0) for v in hurt):
                raise UnsupportedTransition(f"tag clock fixture has potential contact at {tick}: actor={getattr(source,'child',source.tables.fighter.get('name'))} pos={source.x,source.y} attack={oracle.collision.world(source,0)} target={enemy.x,enemy.y,hurt}")
        if not separate and active.pushes and enemy.pushes and any(overlap(u,v) for u in oracle.collision.world(active,2) for v in oracle.collision.world(enemy,2)):
            raise UnsupportedTransition(f"tag clock fixture requires body separation at {tick}")
        def snapshot(actor):
            return dict(move=actor.current,pose=actor.pose,record=team_native_handoff._read(n,actor.actor+0x3a4,"i"),
                        left=team_native_handoff._read(n,actor.actor+0x3a8,"i"),role=actor.slot(0x1b),
                        rank=actor.slot(0x1a),meter=actor.slot(0x42),x=actor.x,y=actor.y,
                        vx=actor.slot(0x9e),vy=actor.slot(0x9f),facing=int(actor.right))
        rows.append(dict(tick=tick,active=slot,request=request,bodies=[snapshot(a),snapshot(b)],bounds=bounds,
                         children=[[(c.child,c.current,c.pose,c.x,c.y) for c in actor.objects.live] for actor in (a,b)]))
    return dict(id=f"{first}.p{player}.{'r' if right else 'l'}",names=names,player=player,right=right,
                gap=gap,enemy_keys=[enemy_keys(t) for t in range(len(masks))],keys=masks,handoffs=handoffs,rows=rows,unopposed_rectangles_verified=True)


def main():
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--build",type=Path,default=ROOT/"build/roster-c61");cli.add_argument("--limit",type=int)
    args=cli.parse_args();args.exe=ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe";args.data=ROOT/"runtime/data02";args.modules=ROOT/"output/native-compare-deps";args.fast=True
    dump=args.build/"skullgirls-foit-dump.exe"
    def deps():return {**runner.dependencies(args,dump),**{Path(p).name:runner.filia.digest(Path(p)) for p in (__file__,team_native_handoff.__file__,children.__file__,children.entities.__file__,ROOT/"scripts/parasoul_live_stunts.py",ROOT/"scripts/roster_team.py",ROOT/"scripts/filia_team.py")}}
    hashes=deps();oracle=FastRosterReference(args.exe,dump,args.data,args.modules);oracle.native.set_floor(64)
    matrix=[(p,r,f) for p in (1,2) for r in (False,True) for f in ("parasoul","filia")][:args.limit]
    args.out.mkdir(parents=True,exist_ok=True);results=[]
    for p,r,f in matrix:
        result=measure(oracle,p,r,f);results.append(result)
        (args.out/(result["id"]+".json")).write_bytes(runner.encode(result))
        print(result["id"],result["handoffs"],"final",[(b["move"],b["role"]) for b in result["rows"][-1]["bodies"]],flush=True)
    if deps()!=hashes:raise RuntimeError("native dependencies changed")
    (args.out/"report.json").write_bytes(runner.encode(dict(scope="unopposed complete two-member regular-tag clocks",sources=hashes,results=results)))
if __name__=="__main__":main()
