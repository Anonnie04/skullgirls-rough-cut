"""Compare per-actor category insert/remove/query with the original dispatchers.

The native map/vector storage is preallocated by the existing reference fixture;
all insert, remove, query and script-result instructions execute in the original.
Opcode 0 in the fixture invokes the original move-entry category reset block;
its synthetic callback result is zero, and the subsequent query is compared.
"""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct
import subprocess
import sys

SHA256 = 'c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--exe',type=Path,required=True)
    cli.add_argument('--runner',type=Path,required=True)
    cli.add_argument('--module-dir',type=Path)
    cli.add_argument('--out',type=Path,required=True)
    a=cli.parse_args()
    if a.module_dir: sys.path.insert(0,str(a.module_dir.resolve()))
    import pefile
    from unicorn import Uc,UC_ARCH_X86,UC_MODE_32
    from unicorn.x86_const import UC_X86_REG_ESP,UC_X86_REG_ECX,UC_X86_REG_EAX,UC_X86_REG_EIP,UC_X86_REG_ESI
    from roster_categories import BASE,SIZE,_registry

    raw=a.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SHA256: raise ValueError('Wrong original executable')
    pe=pefile.PE(data=raw);cpu=Uc(UC_ARCH_X86,UC_MODE_32)
    cpu.mem_map(pe.OPTIONAL_HEADER.ImageBase,(pe.OPTIONAL_HEADER.SizeOfImage+4095)&~4095)
    cpu.mem_write(pe.OPTIONAL_HEADER.ImageBase,pe.get_memory_mapped_image())
    cpu.mem_map(0,0x1000);cpu.mem_map(0x2100000,0x20000);cpu.mem_map(BASE,SIZE)
    actors=[0x2101000,0x2102000];definitions=[0x2106000,0x2106100]
    data,head,count=_registry({actor:definitions for actor in actors})
    cpu.mem_write(BASE,data)
    def put(address,fmt,*values):cpu.mem_write(address,struct.pack('<'+fmt,*values))
    put(0xC60314,'II',head,count)
    for i,definition in enumerate(definitions):
        put(definition+0x20,'III',definition+0x40,definition+0x44,definition+0x44)
        put(definition+0x40,'I',[0x12345678,0x87654321][i])
    put(0x2105000,'III',0x2105010,0,0);put(0x2105010,'II',*definitions)
    for actor in actors:
        put(actor+0x2d0,'B',1);put(actor+0x2d4,'I',actor)
        put(actor+0x330,'I',0x2104000)
    put(0x2104000+0x2ec,'I',0x2105000)
    node,stack,stop=0x2100000,0x211f000,0x211e000
    def call(actor,opcode,tag,comparison=False,relation=1):
        put(node,'9I',relation,0x27,0 if comparison else 0x24,0 if comparison else tag,
            0x24 if comparison else 1,tag if comparison else 0x7f,int(comparison),0,opcode)
        put(stack,'II',stop,actor)
        cpu.reg_write(UC_X86_REG_ESP,stack);cpu.reg_write(UC_X86_REG_ECX,node)
        cpu.emu_start(0x48ce00 if comparison else 0x48c260,stop,count=200000)
        if cpu.reg_read(UC_X86_REG_EIP)!=stop:raise RuntimeError('Native dispatcher did not return')
        return (cpu.reg_read(UC_X86_REG_EAX)&255) if comparison else int(struct.unpack('<f',cpu.mem_read(actor+0x7f*4,4))[0])
    def enter(actor,move):
        put(actor+0x2ec,'I',definitions[move])
        cpu.reg_write(UC_X86_REG_ESP,stack);cpu.reg_write(UC_X86_REG_ESI,actor)
        # Begin after unrelated property copying; execute the unmodified
        # 0049cdf0 registry reset through its first subsequent state write.
        cpu.emu_start(0x49ce13,0x49ce7d,count=200000)
        if cpu.reg_read(UC_X86_REG_EIP)!=0x49ce7d:raise RuntimeError('Native entry reset did not finish')
        return 0
    cases=[(0x76,0,0,0xabcdef01),(0x76,0,0,0xabcdef01),(0x77,1,0,0xabcdef01),
           (0x77,0,1,0xabcdef01),(0x77,0,0,0xabcdef01),(0x77,0,0,0xabcdef01),
           (0x77,0,0,0x12345678),(0x76,0,0,0x12345678),(0x77,0,0,0x12345678),
           (0x76,0,0,0xabcdef01),(0x76,0,1,0xabcdef01),(0,0,0,0xabcdef01),
           (0x77,0,1,0xabcdef01),(0x76,0,0,0xabcdef01),(0,0,0,0xabcdef01)]
    rng=random.Random(0x69dd30)
    tags=[0,0x12345678,0x87654321,0xabcdef01,0xffffffff,0x7fc00001,0xa37cc7e4]
    cases += [(rng.choice([0,0x76,0x77]),rng.randrange(2),rng.randrange(2),rng.choice(tags)) for _ in range(2048)]
    host=subprocess.run([str(a.runner.resolve()),'--evaluate'],input=''.join(' '.join(map(str,c))+'\n' for c in cases),
                        text=True,capture_output=True,check=True,timeout=60)
    actual=[list(map(int,line.split())) for line in host.stdout.splitlines()]
    if len(actual)!=len(cases):raise RuntimeError('Incomplete host output')
    differences=[];rows=[]
    for i,(op,side,move,tag) in enumerate(cases):
        actor=actors[side];put(actor+0x27*4,'f',move)
        result=[enter(actor,move) if op==0 else call(actor,op,tag),call(actor,0x20,tag,True)]
        rows.append(dict(input=cases[i],original=result,host=actual[i]))
        if result!=actual[i]:differences.append(i)
    # Execute the runtime-instance gate in 00491b40 through every relation.
    # The query corpus does not alter the original insertion/reset corpus.
    queries=[(character,opcode,relation,move,tag)
             for character in (0,1) for opcode in (0x20,0x21,0x26,0x27)
             for relation in (1,9,0x11,0x41,0x81,0x91)
             for move in (0,1) for tag in (0x12345678,0x87654321,0)]
    query_host=subprocess.run([str(a.runner.resolve()),'--query'],
        input=''.join(' '.join(map(str,c))+'\n' for c in queries),text=True,capture_output=True,check=True,timeout=60)
    query_actual=list(map(int,query_host.stdout.split()))
    if len(query_actual)!=len(queries):raise RuntimeError('Incomplete category query output')
    query_rows=[]
    for i,(character,opcode,relation,move,tag) in enumerate(queries):
        actor=actors[0]
        put(actor+0x2d0,'B',character)
        put(actor+0x27*4,'f',move)
        for offset in (0x2d4,0x2d8,0x2dc,0x2e0,0x2e4):put(actor+offset,'I',actor)
        enter(actor,move)
        result=call(actor,opcode,tag,opcode in (0x20,0x21),relation)
        query_rows.append(dict(input=queries[i],original=result,host=query_actual[i]))
        if result!=query_actual[i]:differences.append(len(rows)+i)
    report=dict(original_sha256=SHA256,runner_sha256=hashlib.sha256(a.runner.read_bytes()).hexdigest(),
                cases=len(rows)+len(query_rows),differences=differences,results=rows,entity_queries=query_rows,
                scope='Original insert/remove/reset corpus plus live-instance and definition-object category queries through self, owner, opponent, capture, contact and spawner. Not full gameplay.')
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,indent=2)+'\n')
    print(report['cases'],'cases;',len(differences),'differences')
    return bool(differences)

if __name__=='__main__':raise SystemExit(main())
