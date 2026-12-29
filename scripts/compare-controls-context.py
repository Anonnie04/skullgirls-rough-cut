"""Compare 006832A0's Controls asset, pane, owner and activation decisions.

Executes the original initializer from entry through return. Supplies the
menu-owner setting, allocation, string assignments and empty-pane copies.
Those services are recorded/bounded fixtures, not newly verified native bodies.
Native branch decisions, pane count/owner writes, activation flags, resets,
pane initialization, wrapper calls and empty-container cleanup execute normally.
"""
import argparse,hashlib,itertools,json,shlex,struct,subprocess,sys
from pathlib import Path
DIGEST='c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'
ROOT=Path(__file__).resolve().parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe',type=Path,required=True);p.add_argument('--test',type=Path,required=True)
    p.add_argument('--module-dir',type=Path);p.add_argument('--report',type=Path,required=True)
    args=p.parse_args()
    if args.module_dir:sys.path.insert(0,str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_ESP,UC_X86_REG_EIP
    raw=args.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:p.error('Original executable differs from pinned build')
    pe=pefile.PE(data=raw);image=pe.OPTIONAL_HEADER
    uc=Uc(UC_ARCH_X86,UC_MODE_32);uc.mem_map(image.ImageBase,(image.SizeOfImage+4095)&~4095)
    uc.mem_write(image.ImageBase,pe.get_memory_mapped_image());uc.mem_map(0,4096);uc.mem_map(0x2000000,0x200000)
    stop,stack,handler,manager,panes,heap=0x2000000,0x20f0000,0x2100000,0x2110000,0x2120000,0x2140000
    put=lambda a,v:uc.mem_write(a,struct.pack('<I',v&0xffffffff))
    word=lambda a:struct.unpack('<I',uc.mem_read(a,4))[0]
    signed=lambda a:struct.unpack('<i',uc.mem_read(a,4))[0]
    def ret(value=None,popped=0):
        sp=uc.reg_read(UC_X86_REG_ESP);destination=word(sp)
        uc.reg_write(UC_X86_REG_ESP,sp+4+popped)
        if value is not None:uc.reg_write(UC_X86_REG_EAX,value)
        uc.reg_write(UC_X86_REG_EIP,destination)
    strings={};hits={};owner=-1
    def hook(machine,address,size,data):
        sp=uc.reg_read(UC_X86_REG_ESP);this=uc.reg_read(UC_X86_REG_ECX)
        if address==0x44ddf0:
            assert word(sp+4)==32
            ret(heap)
        elif address==0x55fad0:
            key=word(sp+4);data_address=word(key) if word(key+20)>15 else key
            assert bytes(uc.mem_read(data_address,25)).split(b'\0')[0]==b'OPT_STR_MENUOWNER_NO_SAVE'
            put(word(sp+8),owner);ret(1,8)
        elif address==0x452450:
            length=word(sp+8);assert length<128
            strings[this-handler]=bytes(uc.mem_read(word(sp+4),length)).split(b'\0')[0].decode('ascii')
            ret(this,8)
        elif address==0x6cd2a4:ret()
        elif address==0x682a40:
            uc.mem_write(this,bytes(uc.mem_read(word(sp+4),0x6c)));ret(this,4)
        elif address==0x6817b0:
            end=word(this+4);source=word(sp+8)
            assert panes<=end<panes+0xd8
            uc.mem_write(end,bytes(uc.mem_read(source,0x6c)));put(this+4,end+0x6c);put(this+8,panes+0xd8)
            ret(end,8)
        else:return
        hits[f'{address:08X}']=hits.get(f'{address:08X}',0)+1
    addresses=(0x44ddf0,0x55fad0,0x452450,0x6cd2a4,0x682a40,0x6817b0)
    for address in addresses:uc.hook_add(UC_HOOK_CODE,hook,begin=address,end=address)
    inputs=list(itertools.product((-1,0,1,2,3,4,5,20),(-1,0,1,2,3,4,5,6,7,8,9),(-2,-1,0,1,2),(0,14,15,16,17,18),(0,1,2)))
    payload=''.join(' '.join(map(str,c[:4]))+'\n' for c in inputs)
    run=subprocess.run([str(args.test.resolve()),'--compare'],input=payload,text=True,capture_output=True,check=True,timeout=60)
    outputs=[shlex.split(line) for line in run.stdout.splitlines()];assert len(outputs)==len(inputs)
    failures=[]
    for index,((mode,submode,owner,kind,capacity),expected) in enumerate(zip(inputs,outputs)):
        uc.mem_write(stack-0x2000,bytes(0x2100));uc.mem_write(handler,bytes(0x400));uc.mem_write(manager,bytes(0x3000));uc.mem_write(panes,bytes(0x200))
        put(handler+0x1c,manager);put(handler+0x40,kind);put(manager+0x168,mode);put(manager+0x174,submode)
        put(handler+0x60,panes);put(handler+0x64,panes);put(handler+0x68,panes+capacity*0x6c)
        uc.mem_write(handler+0x108,bytes([0xa5])*18)
        strings={};put(stack,stop);uc.reg_write(UC_X86_REG_ESP,stack);uc.reg_write(UC_X86_REG_ECX,handler)
        uc.emu_start(0x6832a0,stop,count=20000)
        assert uc.reg_read(UC_X86_REG_EIP)==stop,'Native initializer did not return'
        count=(word(handler+0x64)-panes)//0x6c
        observed=[strings[0x44],strings[0x74],strings[0x8c],str(signed(handler+0x40)),str(signed(handler+0x70)),str(word(handler+0x6c)),
            str(uc.mem_read(panes+0x47,1)[0]),str(uc.mem_read(panes+0xb3,1)[0] if count>1 else 0)]
        reset=bytes(uc.mem_read(handler+0x108,14))+bytes(uc.mem_read(handler+0x118,2))
        if observed!=expected or count!=int(expected[5]) or reset!=bytes(16):
            failures.append(dict(index=index,input=inputs[index],native=observed,port=expected,count=count,reset=reset.hex()))
    report=dict(original_sha256=DIGEST,test_sha256=sha(args.test),cases=len(inputs),mismatches=len(failures),failures=failures[:20],
        scope=__doc__,function='006832A0',input_sha256=hashlib.sha256(payload.encode()).hexdigest(),interception_hits=hits,
        source_sha256={str(path):sha(ROOT/path) for path in map(Path,('scripts/compare-controls-context.py','src/original_controls_context.hpp','tests/original_controls_context_test.cpp'))})
    args.report.parent.mkdir(parents=True,exist_ok=True);args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({key:report[key] for key in ('cases','mismatches','failures')}))
    return bool(failures)
if __name__=='__main__':raise SystemExit(main())
