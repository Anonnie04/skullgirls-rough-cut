"""Compare recovered tournament decisions against the pinned executable.

0044EA30 executes entry-to-return. Other cases execute the exact decision
blocks: round override 00589170..005891A7, clock override 0058A4DB..0058A4F7,
initial button-check predicate 005F61D7..005F6207, and pause counters/threshold
005A4B14..005A4BEE. The pause inhibition query 005A53B0 is a supplied input.
This verifies components, not complete enclosing functions or UI timing.
Additional native-only traces cover Controller Choice's 21/22 return paths
and main-menu tournament re-entry. UI/allocation/action dispatch are recorded
services; these traces are reported separately from port comparisons.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys

DIGEST='c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'
ROOT=Path(__file__).resolve().parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def cases():
    for mode,flag in itertools.product(range(-1,10),(0,1,2,255)):
        yield ['T',mode,flag]
        for a,b,target in itertools.product((0,1,2,3),(0,1,2,3),(1,2,5)):
            yield ['R',mode,flag,a,b,target]
        for ticks in (-125,0,1,3750,12375,25000):yield ['C',mode,flag,ticks]
        for pending,a,b in itertools.product((0,1),(-1,0,1,2),(-1,0,1,2)):
            yield ['B',mode,flag,pending,a,b]
        for toggle,lobby,freeze in itertools.product(range(2),repeat=3):
            for first,second,one,two in ((0,0,4,4),(0,0,0,0),(18,19,3,3),(-1,19,3,4),
                                        (-1,-1,0,3),(20,21,1,2),(4,7,5,255)):
                yield ['P',mode,flag,toggle,lobby,freeze,first,second,one,two]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe',type=Path,required=True)
    parser.add_argument('--test',type=Path,required=True)
    parser.add_argument('--module-dir',type=Path)
    parser.add_argument('--report',type=Path,required=True)
    args=parser.parse_args()
    if args.module_dir:sys.path.insert(0,str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_ESI,UC_X86_REG_EDI,UC_X86_REG_EBP,UC_X86_REG_ESP,UC_X86_REG_EIP
    raw=args.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:parser.error('Original executable differs from pinned build')
    pe=pefile.PE(data=raw);image=pe.OPTIONAL_HEADER
    uc=Uc(UC_ARCH_X86,UC_MODE_32);uc.mem_map(image.ImageBase,(image.SizeOfImage+4095)&~4095)
    uc.mem_write(image.ImageBase,pe.get_memory_mapped_image());uc.mem_map(0x2000000,0x200000)
    stop,stack,manager,handler,inputs=0x2000000,0x20f0000,0x2100000,0x2110000,0x2120000
    def put(a,v):uc.mem_write(a,int(v&0xffffffff).to_bytes(4,'little'))
    def byte(a,v):uc.mem_write(a,bytes([v&255]))
    def word(a):return int.from_bytes(uc.mem_read(a,4),'little')
    def signed(a):return int.from_bytes(uc.mem_read(a,4),'little',signed=True)
    freeze=0;hits=0
    def hook(machine,address,size,data):
        nonlocal hits
        hits+=1;sp=uc.reg_read(UC_X86_REG_ESP)
        uc.reg_write(UC_X86_REG_EAX,freeze);uc.reg_write(UC_X86_REG_ESP,sp+4)
        uc.reg_write(UC_X86_REG_EIP,word(sp))
    uc.hook_add(UC_HOOK_CODE,hook,begin=0x5a53b0,end=0x5a53b0)
    inputs_list=list(cases())
    payload=''.join(' '.join(map(str,c))+'\n' for c in inputs_list)
    port=subprocess.run([str(args.test.resolve()),'--compare'],input=payload,text=True,capture_output=True,check=True,timeout=60)
    outputs=[[int(v) for v in line.split()] for line in port.stdout.splitlines()]
    if len(outputs)!=len(inputs_list):raise RuntimeError('Missing port output')
    failures=[];groups={}
    for index,(c,expected) in enumerate(zip(inputs_list,outputs)):
        kind,mode,flag,*values=c;groups[kind]=groups.get(kind,0)+1
        uc.mem_write(manager,bytes(0x3000));uc.mem_write(handler,bytes(0x1000));uc.mem_write(stack-0x1000,bytes(0x2000))
        put(manager+0x174,mode);byte(manager+0x178,flag);put(handler+0x1c,manager)
        put(stack,stop);uc.reg_write(UC_X86_REG_ESP,stack);uc.reg_write(UC_X86_REG_EBP,stack-0x100)
        for reg in (UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_EDX,UC_X86_REG_ESI):uc.reg_write(reg,0)
        uc.reg_write(UC_X86_REG_EDI,manager)
        frame=stack-0x100
        if kind=='T':
            uc.reg_write(UC_X86_REG_ECX,manager);start,end=0x44ea30,stop
        elif kind=='R':
            a,b,target=values;put(frame-0xe4,a);uc.reg_write(UC_X86_REG_ESI,b)
            uc.reg_write(UC_X86_REG_EAX,target);start,end=0x589170,0x5891a7
        elif kind=='C':
            put(manager+0x3b8,values[0]);start,end=0x58a4db,0x58a4f7
        elif kind=='B':
            pending,a,b=values;byte(handler+0x64,pending);put(handler+0x224,a);put(handler+0x228,b)
            uc.reg_write(UC_X86_REG_ESI,handler);start,end=0x5f61d7,0x5f6207
        else:
            toggle,lobby,freeze,a,b,one,two=values
            put(manager+8,a);put(manager+12,b);byte(manager+0x25d8,toggle)
            byte(0xc5ea3f,lobby);put(0x844fb8,lobby);put(manager+0x408,0 if lobby else -1)
            put(frame-0x74,inputs);byte(inputs+0x10,one);byte(inputs+0x2c,two)
            start,end=0x5a4b14,0x5a4bee
        uc.emu_start(start,end,count=1000)
        if uc.reg_read(UC_X86_REG_EIP)!=end:raise RuntimeError(f'Native case {index} did not reach boundary')
        if kind in ('T','B'):observed=[uc.reg_read(UC_X86_REG_EAX)&255]
        elif kind=='R':observed=[word(manager+0x25cc)]
        elif kind=='C':observed=[signed(manager+0x3b8)]
        else:observed=[signed(manager+8),signed(manager+12),word(frame-0x70)]
        if observed!=expected:failures.append(dict(index=index,input=c,native=observed,port=expected))
    # Trace the actual return branches, retaining every native state write.
    # No assumption that ordinary Exit Game clears the tournament flag: its
    # 0067F020 branch preserves it, unlike achievements/leaderboards exits.
    actions=[];dispatches=[];heap=0x2130000
    def cstring(a):return bytes(uc.mem_read(a,256)).split(b'\0',1)[0].decode('ascii')
    def sso(a):return cstring(word(a) if word(a+20)>15 else a)
    def service(machine,address,size,data):
        sp=uc.reg_read(UC_X86_REG_ESP);popped=0;value=0
        if address==0x44ddf0:
            assert word(sp+4)<=48;value=heap;uc.mem_write(heap,bytes(256))
        elif address==0x654210:actions.append(sso(word(sp+4)));popped=4
        elif address==0x655200:actions.append(sso(word(sp+4)));popped=8
        elif address==0x6a71e0:assert cstring(word(sp+4))=='Controller_Choice';popped=4
        elif address==0x6582c0:dispatches.append('menu')
        elif address==stop+16:dispatches.append('character_select')
        uc.reg_write(UC_X86_REG_EAX,value);uc.reg_write(UC_X86_REG_ESP,sp+4+popped)
        uc.reg_write(UC_X86_REG_EIP,word(sp))
    for address in (0x44ddf0,0x654210,0x655200,0x4523b0,0x6cd2a4,0x6a71e0,0x5ae6e0,0x6582c0,stop+16):
        uc.hook_add(UC_HOOK_CODE,service,begin=address,end=address)
    traces=[]
    for flag,locked in itertools.product((0,1,2,255),range(2)):
        actions=[];uc.mem_write(manager,bytes(0x3000));uc.mem_write(handler,bytes(0x1000))
        put(handler+0x1c,manager);byte(manager+0x178,flag);byte(0xc5ea2c,locked)
        uc.reg_write(UC_X86_REG_EDI,handler);uc.reg_write(UC_X86_REG_ESP,stack)
        uc.reg_write(UC_X86_REG_EBP,stack-0x100)
        uc.emu_start(0x6536ce,0x653850,count=1000)
        expected=(['ACT_VS_SUB','ACT_LOCAL_MP'] if locked else [])+(['ACT_LOCAL_MP_TOURNAMENT'] if flag else [])
        assert actions==expected and uc.mem_read(manager+0x178,1)==b'\0'
        traces.append(dict(path='main_return',tournament=flag,cancel_locked=locked,actions=list(actions),cleared_before_dispatch=True))
    for mode,flag in itertools.product((21,22),(0,1,2,255)):
        dispatches=[];uc.mem_write(manager,bytes(0x3000));uc.mem_write(handler,bytes(0x1000))
        put(handler+0x1c,manager);put(handler+0x20,handler+0x100)
        put(handler+0x100+0x1c,handler+0x200);put(handler,handler+0x300);put(handler+0x308,stop+16)
        put(manager+0x168,mode);put(manager+0x174,9);byte(manager+0x178,flag)
        uc.reg_write(UC_X86_REG_ESI,handler);uc.reg_write(UC_X86_REG_ECX,manager)
        uc.reg_write(UC_X86_REG_ESP,stack);uc.reg_write(UC_X86_REG_EBP,stack-0x100)
        uc.emu_start(0x6526cc,0x652a8b,count=1000)
        observed=dict(mode=word(manager+0x168),submode=word(manager+0x174),tournament=uc.mem_read(manager+0x178,1)[0],dispatch=list(dispatches))
        assert observed==dict(mode=1 if mode==21 else 2,submode=9 if mode==21 else 0,
            tournament=0 if mode==21 else flag,dispatch=['menu' if mode==21 else 'character_select'])
        traces.append(dict(path='controller_choice_return',incoming_mode=mode,incoming_tournament=flag,observed=observed))
    report=dict(original_sha256=DIGEST,test_sha256=sha(args.test),cases=len(inputs_list),groups=groups,
                mismatches=len(failures),failures=failures,scope=__doc__,pause_query_interceptions=hits,
                native_only_routing_traces=traces,
                source_sha256={p:sha(ROOT/p) for p in ('src/original_tournament.hpp','tests/original_tournament_test.cpp','scripts/compare-tournament.py')})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({key:report[key] for key in ('cases','groups','mismatches')}))
    if failures:print(json.dumps(failures[:3],indent=2))
    return bool(failures)
if __name__=='__main__':raise SystemExit(main())
