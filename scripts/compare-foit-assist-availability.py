"""Compare the stage's assist availability with original 0058D05A..0058D0CB."""
import argparse, hashlib, json, random, struct, subprocess, sys
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe',type=Path,required=True);p.add_argument('--runner',type=Path,required=True)
    p.add_argument('--module-dir',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();sys.path.insert(0,str(a.module_dir.resolve()))
    import pefile
    from unicorn import Uc,UC_ARCH_X86,UC_MODE_32
    from unicorn.x86_const import UC_X86_REG_EBP,UC_X86_REG_EDI,UC_X86_REG_ECX,UC_X86_REG_EIP
    raw=a.exe.read_bytes();digest=hashlib.sha256(raw).hexdigest()
    assert digest=='c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'
    pe=pefile.PE(data=raw);cpu=Uc(UC_ARCH_X86,UC_MODE_32)
    cpu.mem_map(pe.OPTIONAL_HEADER.ImageBase,(pe.OPTIONAL_HEADER.SizeOfImage+4095)&~4095)
    cpu.mem_write(pe.OPTIONAL_HEADER.ImageBase,pe.get_memory_mapped_image())
    cpu.mem_map(0x2100000,0x10000)
    actor,move,stage,stack=0x2100000,0x2101000,0x2102000,0x210f000
    def put(addr,fmt,*v):cpu.mem_write(addr,struct.pack('<'+fmt,*v))
    def bits(v):return struct.unpack('<I',struct.pack('<f',v))[0]
    cases=[];expected=[];rng=random.Random(0x58d05a)
    for kind in [-1,*range(256)]:
        for flags in [0,2048,2047.99,4095.99,-2048,float('nan')]:
            for chain in [0,-1,1,float('nan')]:
                for locked in [0,1]:
                    side=rng.randrange(2)
                    put(actor+0x2ec,'I',move if kind>=0 else 0)
                    put(move+0x14,'B',max(0,kind))
                    put(actor+0x23c,'f',flags);put(actor+0x1f8,'f',chain)
                    put(stage+0x166,'BB',locked if side==0 else 1-locked,locked if side else 1-locked)
                    put(stack-0x120,'I',actor);put(stack-0x124,'I',3*side);put(stack-0x134,'I',0)
                    cpu.reg_write(UC_X86_REG_EBP,stack);cpu.reg_write(UC_X86_REG_EDI,stage)
                    cpu.emu_start(0x58d05a,0x58d0cb,count=100)
                    assert cpu.reg_read(UC_X86_REG_EIP)==0x58d0cb
                    value=cpu.reg_read(UC_X86_REG_ECX);expected.append(value if value<0x80000000 else value-0x100000000)
                    cases.append([kind,bits(flags),bits(chain),locked])
    output=subprocess.check_output([a.runner,'--availability'],input=''.join(' '.join(map(str,c))+'\n' for c in cases).encode())
    actual=list(map(int,output.split()));assert len(actual)==len(expected)
    diff=[dict(case=i,input=cases[i],original=x,host=y) for i,(x,y) in enumerate(zip(expected,actual,strict=True)) if x!=y]
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(dict(original_sha256=digest,runner_sha256=hashlib.sha256(a.runner.read_bytes()).hexdigest(),
        cases=len(cases),differences=diff,scope='All byte-valued move types, null definition, lock bit, stage latch, chain availability; both teams'),indent=2)+'\n')
    print(len(cases),'cases;',len(diff),'differences')
    return bool(diff)

if __name__=='__main__':raise SystemExit(main())
