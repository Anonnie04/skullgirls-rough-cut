"""Legal Sekhmet return and regular-tag continuity with scoped x86 references.

This observes native owner/child clocks and regular-tag stage handoffs. The
complete host match is replayed normally and from a snapshot. It does not
claim a full native collision-stage or presentation comparison.
"""
import argparse
from collections import Counter
import hashlib
import subprocess
from roster_inventory import ROOT
from roster_reserve_tools import runner
from pathlib import Path
import sys,json
from copy import copy
from functools import partial
import roster_action_categories as actions
from filia_inventory import D,B,F,HP,LP,MP,MK,mirror
from filia_reference import _Trial,_Viewport,UnsupportedTransition
from roster_fast import FastRosterReference
from roster_team import Reserve
import roster_spawn_scene as objects
import roster_entities as entities
import team_native_handoff
class Owner(Reserve):
 def apply_frame(self,frame,*,variant=False):
  for s in frame['spawns']:
   if self.tables.arguments[2]=='eliza':self.objects.spawn(self,s)
   elif s['child'] not in self.tables.visual or any(e[4][0] not in (1,32) for e in s['script']):raise UnsupportedTransition(f'child {s["child"]} outside owner pilot')
  return _Trial.apply_frame(self,dict(frame,spawns=[]),variant=variant)
def measure(o,player=1,right=True,kind=2,opponent='filia'):
 n=o.native;n.put(0xc5efe4,'I',1)
 tables=[o.table('eliza'),o.table('filia'),o.table(opponent)]
 for t in tables:t.supported=range(len(t.moves))
 ids=[{m['name']:m['index'] for m in t.moves} for t in tables]
 x=1200 if right else 2550;ex=x+(1300 if right else -1300)
 a=Owner(n,tables[0],right,x,1300,500);a.configure(0,False,ids[0]['Stand'],player)
 bn,en=copy(n),copy(n);bn.entity+=0x20000;en.entity+=0x40000
 b=Owner(bn,tables[1],right,x,1300,500);b.configure(1,False,ids[1]['Offscreen_Idle_Loop'],player)
 enemy=Owner(en,tables[2],not right,ex,1300,500);enemy.configure(0,False,ids[2]['Stand'],3-player)
 for actor in (a,b):n.put(actor.actor+0x2d8,'I',enemy.actor);actor.set(0xf,0);actor.set(0x10,3750)
 n.put(enemy.actor+0x2d8,'I',a.actor);b.point=a.actor
 view=_Viewport(a);a.viewport=b.viewport=enemy.viewport=view
 if not hasattr(o,'eliza_bank'):n.cpu.mem_map(objects.BASE,entities.STRIDE*2*objects.LIMIT);o.eliza_bank={}
 pair=(a,enemy) if player==1 else (enemy,a)
 a.objects=objects._Objects(o.collision,pair,player-1,o.eliza_bank,{'seeded'})
 if opponent=='eliza':enemy.objects=objects._Objects(o.collision,pair,2-player,o.eliza_bank,{'seeded'})
 base,image,head,count=actions._template([a])
 installed=False
 def install():
  nonlocal installed
  if installed:return
  n.cpu.mem_write(base,image);n.put(0xC60314,'II',head,count);installed=True
 a.dispatch=partial(actions._dispatch,a,a.dispatch,install)
 punch=LP<<kind
 keys=[0]*4+[D,D|B,B|punch]+[0]*80+[D,D|F,F|LP]+[0]*100+[MP|MK]+[0]*249+[MP|MK]+[0]*350+[LP]+[0]*100
 if not right:keys=list(map(mirror,keys))
 active,reserve,slot,order=a,b,0,[0,1,2];rows=[];hs=[]
 for tick,key in enumerate(keys):
  first_selection=len(a.path)
  view.pair(active,enemy,tick==0)
  reserve.set(0x1f,active.x);reserve.set(0x20,active.y+n.floor)
  reserve.advance(key);enemy.advance(0);active.advance(key)
  if active.slot(0x93):
   h=team_native_handoff.regular_tag(reserve,active,enemy,player,slot,1-slot,order=order);h['tick']=tick;hs.append(h);order,slot=h['order'],1-slot;active,reserve=reserve,active
  a.objects.advance()
  if opponent=='eliza':enemy.objects.advance()
  row=dict(tick=tick,selections=a.path[first_selection:],active=slot,move=a.current,role=a.slot(0x1b),life=a.slot(0x40),meter=a.slot(0x42),partner_move=b.current,partner_role=b.slot(0x1b),enemy_move=enemy.current,enemy_life=enemy.slot(0x40),anchor=[a.slot(0x63),a.slot(0x64),a.slot(0x65),a.slot(0xa8),a.slot(0xa9)],x=a.x,y=a.y,children=[(v.child,v.current,v.pose,v.x,v.y) for v in a.objects.live])
  rows.append(row)
 return dict(id=f'eliza.p{player}.sekhmet-{kind}.vs-{opponent}.'+('r' if right else 'l'),player=player,right=right,kind=kind,opponent=opponent,keys=keys,rows=rows,handoffs=hs,created=a.objects.created)


def sha(path):
 return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def matrix():
 return [(p,r,k,o) for p in (1,2) for r in (False,True) for k in range(3) for o in ('eliza','filia')]

def positive(row):
 frames=row['rows'];handoffs=row['handoffs'];kind=row['kind']
 if len(frames)!=892 or [f['tick'] for f in frames]!=list(range(892)):return False
 entered=(218,215,223)[kind]
 before=frames[189]['life']
 return (any(entered in f['selections'] for f in frames[:87]) and any(f['move']==259 for f in frames[:87])
  and any(f['move'] in (293,295,296,214) for f in frames[87:150])
  and frames[189]['move']==21 and 0<before<15500
  and [(h['old_slot'],h['new_slot'],h['tick']) for h in handoffs]==[(0,1,190),(1,0,440)]
  and all(f['life']==before for f in frames[189:])
  and all(f['active']==1 and f['role']==0 and f['partner_role']==1 for f in frames[190:440])
  and frames[-1]['move']==21 and frames[-1]['role']==1 and frames[-1]['active']==0
  and any(f['move']==119 for f in frames[791:])
  and row['created'].count(42)==1 and row['created'].count(34)==1
  and any(any(c[0]==42 for c in f['children']) for f in frames[:150])
  and all(not any(c[0] in (42,34) for c in f['children']) for f in frames[790:]))

def validate(report,sources,full=True):
 rows=report['results'];expected=set(matrix());actual={(r['player'],r['right'],r['kind'],r['opponent']) for r in rows}
 if report['sources']!=sources or len(actual)!=len(rows) or not actual<=expected or full and actual!=expected:
  raise ValueError('Changed native identity or incomplete Sekhmet team matrix')
 if report['cases']!=len(rows) or report['full_panel']!=(actual==expected) or report['ticks']!=sum(len(r.get('rows',[])) for r in rows):
  raise ValueError('Inconsistent native panel counts')
 if report['counts']!=Counter(r['status'] for r in rows):raise ValueError('Changed original grades')
 for r in rows:
  if r['status']=='confirmed' and (not r['confirmed'] or not positive(r)):raise ValueError('Unconfirmed native Sekhmet/tag outcome '+r['id'])
 return rows

def compare(rows,text,exit_code):
 actual={};traces={};current=None
 for line in text.splitlines():
  parts=line.split()
  if not parts:continue
  if parts[0]=='ELIZA_TEAM':
   if len(parts)!=11:raise ValueError('Malformed Eliza host milestone')
   key=(int(parts[1]),bool(int(parts[2])),int(parts[3]),parts[4])
   if key in actual:raise ValueError('Duplicate host milestone')
   actual[key]=dict(earned=float(parts[5]),final=float(parts[6]),anchors=int(parts[7]),ticks=int(parts[8]),confirmed=int(parts[9]),restored=int(parts[10]))
  elif parts[0]=='TRACE_BEGIN':
   if current is not None:raise ValueError('Nested host trace')
   current=(int(parts[1]),bool(int(parts[2])),int(parts[3]),parts[4]);traces[current]=[]
  elif parts[0]=='TRACE_END':current=None
  elif current is not None:
   if len(parts)!=17:raise ValueError('Malformed complete host tag observation')
   traces[current].append(list(map(float,parts)))
 results=[]
 for r in rows:
  key=(r['player'],r['right'],r['kind'],r['opponent']);a=actual.pop(key,None);trace=traces.pop(key,[])
  if a is None:
   results.append(dict(id=r['id'],status='error',reason='Missing complete legal-input host outcome'));continue
  if len(trace)!=702 or [int(f[0]) for f in trace]!=list(range(190,892)) or a['ticks']!=892 or a['restored']!=1:
   raise ValueError('Truncated host tag/recovery timeline')
  if r['status']!='confirmed':results.append(dict(id=r['id'],status=r['status'],host=a));continue
  expected=dict(earned=r['rows'][189]['life'],final=r['rows'][-1]['life'],anchors=1)
  differences={k:[value,a[k]] for k,value in expected.items() if not runner.filia.equal(value,a[k])}
  if a['confirmed']!=1:raise ValueError('Unconfirmed legal host team outcome')
  if trace[-1][1:4]!=[0.,0.,0.] or trace[-1][5]!=0 or trace[-1][8]!=21:
   raise ValueError('Host did not complete both tag and departure phases')
  results.append(dict(id=r['id'],status='different' if differences else 'matched',differences=differences,host=a,host_observations=len(trace)))
 if current is not None or actual or traces or exit_code not in (0,1,2):raise ValueError('Unexpected host inputs or exit')
 return results

def main():
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('--build',type=Path,default=ROOT/'build/roster-c60');cli.add_argument('--data',type=Path,default=ROOT/'runtime/data02')
 cli.add_argument('--exe',type=Path,default=ROOT.parent/'steamapps/common/Skullgirls/SkullGirls.exe');cli.add_argument('--modules',type=Path,default=ROOT/'output/native-compare-deps')
 cli.add_argument('--out',type=Path,required=True);cli.add_argument('--reference',type=Path);cli.add_argument('--host',type=Path);cli.add_argument('--host-manifest',type=Path);cli.add_argument('--limit',type=int)
 args=cli.parse_args();args.fast=True;args.out.mkdir(parents=True,exist_ok=True)
 dump=args.build/'skullgirls-foit-dump.exe'
 paths=[Path(__file__),Path(team_native_handoff.__file__),Path(actions.__file__),ROOT/'scripts/roster_categories.py',Path(objects.__file__),Path(entities.__file__),ROOT/'scripts/roster_team.py',ROOT/'scripts/filia_team.py',ROOT/'scripts/filia_reference.py',ROOT/'scripts/roster_reference.py',ROOT/'scripts/roster_fast.py']
 def dependencies():return {**runner.dependencies(args,dump),**{p.name:sha(p) for p in paths}}
 sources=dependencies()
 if args.reference:
  report=json.loads(args.reference.read_bytes());rows=validate(report,sources)
 else:
  oracle=FastRosterReference(args.exe,dump,args.data,args.modules);oracle.native.set_floor(64);rows=[]
  for p,r,k,o in matrix()[:args.limit or 24]:
   try:
    row=measure(oracle,p,r,k,o);row['confirmed']=positive(row);row['status']='confirmed' if row['confirmed'] else 'unreached'
   except UnsupportedTransition as error:
    row=dict(id=f'eliza.p{p}.sekhmet-{k}.vs-{o}.'+('r' if r else 'l'),player=p,right=r,kind=k,opponent=o,rows=[],reason=str(error),status='unsupported',confirmed=False)
   rows.append(row);print(row['id'],row['status'],flush=True)
  report=dict(sources=sources,cases=len(rows),full_panel=len(rows)==24,ticks=sum(len(r['rows']) for r in rows),counts=Counter(r['status'] for r in rows),results=rows)
  validate(report,sources,full=not args.limit)
 if sources!=dependencies():raise RuntimeError('Scoped native dependencies changed during measurement')
 (args.out/'original.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
 if args.host:
  run=subprocess.run([args.host,args.data,*([str(args.limit)] if args.limit else [])],capture_output=True,text=True)
  (args.out/'host.log').write_text(run.stdout+run.stderr)
  compared=compare(rows,run.stdout,run.returncode)
  result=dict(scope='native owner/child and stage-handoff resource milestones; complete host legal tag and restoration',host_sha256=sha(args.host),host_log_sha256=sha(args.out/'host.log'),reference_sha256=sha(args.out/'original.json'),cases=len(compared),counts=Counter(r['status'] for r in compared),results=compared)
  if args.host_manifest:result['host_inputs_sha256']=sha(args.host_manifest)
  (args.out/'comparison.json').write_text(json.dumps(result,indent=2)+'\n');print(result['counts'])
  return int(any(r['status']!='matched' for r in compared))
 print(report['counts'],report['ticks'],'native owner ticks')
 return int(any(r['status']!='confirmed' for r in rows))

if __name__=='__main__':raise SystemExit(main())
