"""Execute original 0048c260/0048ce00 voice and complete team-category queries."""
import argparse,hashlib,json,random,struct,subprocess,sys
from pathlib import Path

EXE_SHA='c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--exe',type=Path,required=True);p.add_argument('--runner',type=Path,required=True)
 p.add_argument('--module-dir',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
 a=p.parse_args();sys.path.insert(0,str(a.module_dir.resolve()))
 import pefile
 from unicorn import Uc,UC_ARCH_X86,UC_MODE_32
 from unicorn.x86_const import UC_X86_REG_ECX,UC_X86_REG_ESP,UC_X86_REG_EAX,UC_X86_REG_EIP
 from roster_categories import BASE,SIZE,_registry
 raw=a.exe.read_bytes();assert hashlib.sha256(raw).hexdigest()==EXE_SHA
 pe=pefile.PE(data=raw);cpu=Uc(UC_ARCH_X86,UC_MODE_32)
 cpu.mem_map(pe.OPTIONAL_HEADER.ImageBase,(pe.OPTIONAL_HEADER.SizeOfImage+4095)&~4095)
 cpu.mem_write(pe.OPTIONAL_HEADER.ImageBase,pe.get_memory_mapped_image())
 cpu.mem_map(0,4096);cpu.mem_map(0x2100000,0x40000);cpu.mem_map(BASE,SIZE)
 actors=[0x2101000+i*0x1000 for i in range(6)]
 definitions=[0x2109000+i*0x100 for i in range(6)]
 pristine,head,count=_registry({actor:[definition] for actor,definition in zip(actors,definitions)})
 def put(address,fmt,*values):cpu.mem_write(address,struct.pack('<'+fmt,*values))
 node,stack,stop,game=0x2100000,0x213f000,0x213e000,0x2120000
 put(0xC5EA4C,'I',game)
 for i,(actor,definition) in enumerate(zip(actors,definitions)):
  meta=0x210a000+i*0x400;index=0x2110000+i*0x100
  put(actor+0x2d0,'B',1);put(actor+0x2d4,'I',actor)
  put(actor+0x2d8,'I',actor);put(actor+0x330,'I',meta);put(actor+0x2ec,'I',definition)
  put(meta+0x2ec,'I',index);put(index,'I',index+16);put(index+16,'I',definition)
  put(actor+0x27*4,'f',0)
 def call(actor,op,flags,right,test=False):
  put(node,'9I',flags,0x27,0 if test else 0x24,0 if test else right,
      0 if test else 1,right if test else 0x92,int(test),0,op)
  # Voice operands are numeric literals; category operands preserve raw words.
  if op==0x36 and not test:put(node+8,'I',0)
  put(stack,'II',stop,actor);cpu.reg_write(UC_X86_REG_ESP,stack);cpu.reg_write(UC_X86_REG_ECX,node)
  cpu.emu_start(0x48ce00 if test else 0x48c260,stop,count=200000)
  if cpu.reg_read(UC_X86_REG_EIP)!=stop:raise RuntimeError('Original query did not return')
  return cpu.reg_read(UC_X86_REG_EAX)&255 if test else int(struct.unpack('<f',cpu.mem_read(actor+0x92*4,4))[0])
 def bits(value):return struct.unpack('<I',struct.pack('<f',value))[0]
 cases=[]
 for kind in (0,1):
  for flags in ((1,9,0x11) if kind==0 else (1,)):
   for character in (0,1):
    for voice in (-1,0,1,7):
     for number in (-1.9,-1.,-.5,0.,.9,1.,1.9,7.,8.):
      cases.append((kind,flags,character,1,voice,bits(number),0,0,0,63,0))
 rng=random.Random(0x48c260)
 for i in range(2048):
  cases.append((2,1,1,rng.choice([-1,0,1,1.9,2,2.9,3]),0,0,
                rng.choice([0,0xffffffff,0x7fc00001,0x2047fb16,0x33534eae]),
                rng.randrange(64),rng.randrange(64),rng.randrange(64),rng.randrange(6)))
 output=subprocess.check_output([str(a.runner.resolve()),'--evaluate'],
           input=''.join(' '.join(map(str,c))+'\n' for c in cases).encode(),timeout=60)
 actual=[int(v) for v in output.splitlines()];assert len(actual)==len(cases)
 orders=((0,1,2),(0,2,1),(1,0,2),(1,2,0),(2,0,1),(2,1,0))
 rows=[];differences=[]
 for index,c in enumerate(cases):
  kind,flags,character,side,voice,word,tag,mask,dynamic,present,order=c
  cpu.mem_write(BASE,pristine);put(0xC60314,'II',head,count)
  for i,(actor,definition) in enumerate(zip(actors,definitions)):
   put(actor+0x2d0,'B',character if i==0 else 1)
   put(actor+0x64,'f',side if i==0 else 1+i//3)
   put(0x210a000+i*0x400+0x35c,'i',voice)
   put(definition+0x20,'III',definition+0x40,definition+0x40+(4 if mask&(1<<i) else 0),definition+0x44)
   put(definition+0x40,'I',tag)
   put(game+0x1d4+i*4,'I',actor if present&(1<<i) else 0)
   if dynamic&(1<<i):call(actor,0x76,1,tag)
  for team in (0,1):put(game+0x19c+team*12,'3I',*(team*3+i for i in orders[order]))
  original=call(actors[0],0x2f if kind==2 else 0x36,flags,tag if kind==2 else word,kind==0)
  rows.append(dict(input=c,original=original,host=actual[index]))
  if original!=actual[index]:differences.append(index)
 report=dict(original_sha256=EXE_SHA,runner_sha256=hashlib.sha256(a.runner.read_bytes()).hexdigest(),
             cases=len(rows),differences=differences,results=rows,
             scope='Original comparison/assignment voice query; six actor team table, order permutations, missing actors, static and dynamic category identifiers')
 a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,indent=2)+'\n')
 print(len(rows),'native cases;',len(differences),'differences')
 if differences:print([rows[i] for i in differences[:3]])
 return bool(differences)
if __name__=='__main__':raise SystemExit(main())
