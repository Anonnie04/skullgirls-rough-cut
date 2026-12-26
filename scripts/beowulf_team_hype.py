"""Original earned Hype continuity through legal regular-tag requests and recovery."""
import argparse
from collections import Counter
from copy import copy
import json
from pathlib import Path
import struct
import subprocess

from filia_reference import UnsupportedTransition, _Trial, _Viewport
from roster_fast import FastRosterReference
from roster_inventory import ROOT
from roster_reserve_tools import runner
from roster_team import Reserve
import roster_entities as entities
import team_native_handoff


class Owner(Reserve):
    def apply_frame(self,frame,*,variant=False):
        for spawn in frame["spawns"]:
            if self.tables.arguments[2]=="beowulf" and spawn["child"]==9:
                self.coordinator.spawn(self,spawn)
                continue
            if spawn["child"] not in self.tables.visual or any(e[4][0] not in (1,32) for e in spawn["script"]):
                raise UnsupportedTransition(f"interactive child {spawn['child']} in Hype/tag owner control")
            self.omitted.append(spawn["child"])
        return _Trial.apply_frame(self,dict(frame,spawns=[]),variant=variant)


def preparation(hold):
    return [0]*4+[16]*hold+[0]*80


def measure(oracle,player,right,opponent,hold):
    n=oracle.native;n.set_floor(64);n.put(0xc5efe4,"I",1)
    table,filia,opponent_table=(oracle.table(name) for name in ("beowulf","filia",opponent))
    for t in (table,filia,opponent_table):t.supported=range(len(t.moves))
    ids=[{m["name"]:m["index"] for m in t.moves} for t in (table,filia,opponent_table)]
    x=1200 if right else 2550;enemy_x=x+(1300 if right else -1300)
    a=Owner(n,table,right,x,1300,500);a.configure(0,False,ids[0]["Stand"],player)
    other,enemy_native=copy(n),copy(n);other.entity+=0x20000;enemy_native.entity+=0x40000
    b=Owner(other,filia,right,x,1300,500);b.configure(1,False,ids[1]["Offscreen_Idle_Loop"],player)
    enemy=Owner(enemy_native,opponent_table,not right,enemy_x,1300,500)
    enemy.configure(0,False,ids[2]["Stand"],3-player)
    for actor in (a,b):
        n.put(actor.actor+0x2d8,"I",enemy.actor);actor.set(0xf,0);actor.set(0x10,3750)
    n.put(enemy.actor+0x2d8,"I",a.actor);b.point=a.actor
    view=_Viewport(a);a.viewport=b.viewport=view
    for actor in (a,b,enemy):actor.omitted=[]
    if not getattr(oracle,"_beowulf_hype_children",False):
        n.cpu.mem_map(entities.ACTORS,entities.STRIDE*entities.LIMIT*2)
        oracle._beowulf_hype_children=True;oracle.beowulf_hype_decks={}
    for side,actor in enumerate((a,enemy)):
        if actor.tables.arguments[2]=="beowulf":
            actor.coordinator=entities._Manager(actor,side,oracle.beowulf_hype_decks,{"seeded"})
    first_tag=len(preparation(hold))
    keys=preparation(hold)+[32|256]+[0]*249+[32|256]+[0]*400
    active,reserve,slot,order=a,b,0,[0,1,2];rows=[];handoffs=[];loaded=None
    for tick,key in enumerate(keys):
        view.pair(active,enemy,tick==0)
        reserve.set(0x1f,active.x);reserve.set(0x20,active.y+n.floor)
        reserve.advance(0);enemy.advance(0);active.advance(key)
        for actor in (a,b,enemy):
            if hasattr(actor,"coordinator"):actor.coordinator.tick(lambda:None)
        if tick==first_tag-1:loaded=dict(move=a.current,hype=a.slot(0x64))
        if active.slot(0x93):
            before=a.slot(0x64)
            result=team_native_handoff.regular_tag(reserve,active,enemy,player,slot,1-slot,order=order)
            handoffs.append(dict(tick=tick,before=before,after=a.slot(0x64),**result))
            order,slot=result["order"],1-slot;active,reserve=reserve,active
        rows.append(dict(tick=tick,active=slot,move=a.current,point=a.slot(0x1b),hype=a.slot(0x64)))
    expected_hype={0:0.0,35:0.5428571701049805,180:3.0}[hold]
    confirmed=(loaded["move"]==ids[0]["Stand"] and loaded["hype"]==expected_hype and
        [(h["old_slot"],h["new_slot"]) for h in handoffs]==[(0,1),(1,0)] and
        all(h["before"]==h["after"]==loaded["hype"] for h in handoffs) and
        all(r["hype"]==loaded["hype"] for r in rows[first_tag:]) and
        a.current==ids[0]["Stand"] and slot==0)
    return dict(id=f"beowulf.vs-{opponent}.p{player}.hype-tag-{hold}.{'r' if right else 'l'}",
        player=player,right=right,opponent=opponent,hold=hold,keys=keys,first_tag=first_tag,loaded=loaded,
        handoffs=handoffs,rows=rows,final=a.slot(0x64),confirmed=confirmed,
        hype_children=a.coordinator.created,hype_child_updates=a.coordinator.updates,
        omitted_children=sorted(set(a.omitted+b.omitted+enemy.omitted)),status="confirmed" if confirmed else "unreached")


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--host",type=Path)
    cli.add_argument("--host-pins",type=Path)
    cli.add_argument("--exe",type=Path,default=ROOT.parent/"steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--dump",type=Path,default=ROOT/"build/roster-w57/skullgirls-foit-dump.exe")
    cli.add_argument("--data",type=Path,default=ROOT/"runtime/data02")
    cli.add_argument("--modules",type=Path,default=ROOT/"output/native-compare-deps")
    cli.add_argument("--limit",type=int)
    args=cli.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    sources={p.name:runner.filia.digest(p) for p in (Path(__file__),Path(team_native_handoff.__file__),
             args.exe,args.dump,args.data/"characters-foits.gfs",ROOT/"scripts/roster_team.py",
             ROOT/"scripts/filia_team.py",ROOT/"scripts/roster_reference.py",ROOT/"scripts/filia_reference.py",
             ROOT/"scripts/roster_fast.py",ROOT/"scripts/roster_entities.py",*sorted((ROOT/"scripts").glob("original_*.py")))}
    path=args.out/"original.json"
    matrix=[(p,r,o,h) for p in (1,2) for r in (False,True) for o in ("beowulf","filia") for h in (0,35,180)]
    if args.limit:matrix=matrix[:args.limit]
    if path.exists():
        original=json.loads(path.read_bytes())
        if original["sources"]!=sources:raise ValueError("Changed original Hype/team dependencies")
        results=original["results"]
        if [(r["player"],r["right"],r["opponent"],r["hold"]) for r in results]!=matrix:
            raise ValueError("Changed Hype/team control matrix")
    else:
        oracle=FastRosterReference(args.exe,args.dump,args.data,args.modules);results=[]
        for player,right,opponent,hold in matrix:
            row=measure(oracle,player,right,opponent,hold);results.append(row)
            print(row["id"],row["status"],row["loaded"],row["final"],flush=True)
        original=dict(sources=sources,full_panel=len(results)==24,cases=len(results),
                      counts=Counter(r["status"] for r in results),ticks=sum(len(r["rows"]) for r in results),results=results)
        path.write_bytes(runner.encode(original))
    if (original["cases"]!=len(matrix) or original["full_panel"]!=(len(matrix)==24)
        or original["counts"]!=Counter(r["status"] for r in results)
        or original["ticks"]!=sum(len(r["rows"]) for r in results)):
        raise ValueError("Inconsistent original Hype/team report")
    for row in results:
        first_tag=len(preparation(row["hold"]))
        expected_keys=preparation(row["hold"])+[32|256]+[0]*249+[32|256]+[0]*400
        if (row["keys"]!=expected_keys or row["first_tag"]!=first_tag or len(row["rows"])!=len(expected_keys)
            or [r["tick"] for r in row["rows"]]!=list(range(len(expected_keys)))):
            raise ValueError("Incomplete original Hype/team inputs")
        if row["status"]=="confirmed" and (not row["confirmed"] or row["loaded"]["move"]!=21
            or row["loaded"]["hype"]!={0:0.0,35:0.5428571701049805,180:3.0}[row["hold"]]
            or row["rows"][0]["hype"]!=0 or row["rows"][-1]["active"]!=0 or row["rows"][-1]["move"]!=21
            or [(h["old_slot"],h["new_slot"]) for h in row["handoffs"]]!=[(0,1),(1,0)]
            or any(h["before"]!=h["after"] or h["after"]!=row["loaded"]["hype"] for h in row["handoffs"])
            or any(r["hype"]!=row["loaded"]["hype"] for r in row["rows"][first_tag:])
            or row["final"]!=row["loaded"]["hype"]):
            raise ValueError("Unconfirmed original Hype/team resource milestone")
    if args.host:
        binary=runner.filia.digest(args.host)
        if args.host_pins:
            pins=json.loads(args.host_pins.read_bytes())
            if pins["observer_sha256"]!=binary:raise ValueError("Hype/team observer differs from pinned source")
        run=subprocess.run([args.host,args.data,*([str(args.limit)] if args.limit else [])],capture_output=True,text=True,timeout=600)
        text=run.stdout+run.stderr;(args.out/"host.log").write_text(text,encoding="utf-8")
        values={}
        for line in run.stdout.splitlines():
            if line.startswith("HYPE_TEAM "):
                _,player,right,opponent,hold,loaded,returned,matched,restored,ticks=line.split()
                key=(int(player),bool(int(right)),opponent,int(hold))
                if key in values:raise ValueError("Duplicate Hype/team host result")
                values[key]=dict(loaded=float(loaded),returned=float(returned),matched=int(matched),restored=int(restored),ticks=int(ticks))
                if values[key]["matched"]!=int(float(loaded)==float(returned)) or int(restored)!=1 or int(ticks)<=0:
                    raise ValueError("Invalid Hype/team host grade")
        compared=[]
        for row in results:
            actual=values.pop((row["player"],row["right"],row["opponent"],row["hold"]),None)
            if actual is None:status="error"
            elif not row["confirmed"]:status=row["status"]
            else:
                eq=lambda a,b:struct.pack("<f",a)==struct.pack("<f",b)
                status="matched" if eq(actual["loaded"],row["loaded"]["hype"]) and eq(actual["returned"],row["final"]) and actual["restored"]==1 else "different"
            compared.append(dict(id=row["id"],status=status,original_loaded=row["loaded"],original_final=row["final"],host=actual))
        if values:raise ValueError("Unsubmitted Hype/team host case")
        comparison=dict(scope="Original owner Hype continuity and recovered legal host tag milestones",host_sha256=binary,
            original_sha256=runner.filia.digest(path),exit_code=run.returncode,cases=len(compared),
            counts=Counter(r["status"] for r in compared),results=compared)
        if args.host_pins:comparison["host_pins_sha256"]=runner.filia.digest(args.host_pins)
        (args.out/"comparison.json").write_bytes(runner.encode(comparison));print(comparison["counts"],flush=True)
        if binary!=runner.filia.digest(args.host):raise ValueError("Hype/team host changed")
        return int(run.returncode or any(r["status"]!="matched" for r in compared))
    return int(any(r["status"]!="confirmed" for r in results))


if __name__=="__main__":raise SystemExit(main())
