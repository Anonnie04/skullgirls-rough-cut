"""Compare the shared move-entry reset with unmodified 0049cdf0 instructions."""
import argparse,hashlib,json,random,struct,subprocess,sys
from pathlib import Path

SHA256='c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe',type=Path,required=True);p.add_argument('--runner',type=Path,required=True)
    p.add_argument('--module-dir',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();sys.path.insert(0,str(a.module_dir.resolve()))
    import pefile
    from unicorn import Uc,UC_ARCH_X86,UC_MODE_32
    from unicorn.x86_const import UC_X86_REG_ESI,UC_X86_REG_EIP
    raw=a.exe.read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA256
    pe=pefile.PE(data=raw);cpu=Uc(UC_ARCH_X86,UC_MODE_32)
    cpu.mem_map(pe.OPTIONAL_HEADER.ImageBase,(pe.OPTIONAL_HEADER.SizeOfImage+4095)&~4095)
    cpu.mem_write(pe.OPTIONAL_HEADER.ImageBase,pe.get_memory_mapped_image())
    cpu.mem_map(0x2100000,0x10000)
    actor,defaults,move=0x2100000,0x2101000,0x2102000
    def put(addr,fmt,*values):cpu.mem_write(addr,struct.pack('<'+fmt,*values))
    rng=random.Random(0x49cdf0);cases=[];expected=[]
    def bits(v):return struct.unpack('<I',struct.pack('<f',v))[0]
    for i in range(1024):
        target=[0,1,110,144,501,65535,rng.randrange(65536)][i%7]
        outgoing=target if i%3==0 else rng.randrange(65536)
        flags=rng.getrandbits(32)
        script_flags=[rng.getrandbits(32) for _ in range(3)]
        values=[bits(rng.uniform(-500,500)) for _ in range(177)]
        values[0x27]=bits(outgoing)
        initial=[bits(rng.uniform(-5,5)) for _ in range(177)]
        cases.append([target,outgoing,flags,*script_flags,*values,*initial])
        put(actor,'177I',*values);put(defaults,'177I',*initial)
        put(actor+0x364,'I',flags);put(actor+0x2e8,'II',defaults,move);put(move,'H',target)
        put(actor+0x2c4,'3I',*script_flags)
        cpu.reg_write(UC_X86_REG_ESI,actor)
        # Numeric/flag reset after the separately tested category registry.
        # Stop before character-only registry and presentation side effects.
        cpu.emu_start(0x49ce7d,0x49cf81,count=1000)
        assert cpu.reg_read(UC_X86_REG_EIP)==0x49cf81
        expected.append([struct.unpack('<I',cpu.mem_read(actor+0x364,4))[0],
                         *struct.unpack('<177I',cpu.mem_read(actor,177*4)),
                         *struct.unpack('<3I',cpu.mem_read(actor+0x2c4,12))])
    output=subprocess.check_output([a.runner,'--evaluate'],input=''.join(' '.join(map(str,c))+'\n' for c in cases).encode())
    actual=[list(map(int,line.split())) for line in output.splitlines()]
    assert len(actual)==len(expected)
    differences=[dict(case=i,fields=[j for j,(x,y) in enumerate(zip(e,h,strict=True)) if x!=y])
                 for i,(e,h) in enumerate(zip(expected,actual,strict=True)) if e!=h]
    report=dict(original_sha256=SHA256,host_sha256=hashlib.sha256(a.runner.read_bytes()).hexdigest(),
                cases=len(cases),differences=differences,scope='All 177 numeric slots, 32 engine flags, and 96 independent authored flags after move entry; self-links, engine latch and definition defaults',
                input_sha256=hashlib.sha256(json.dumps(cases).encode()).hexdigest())
    a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(report,indent=2)+'\n')
    print(len(cases),'cases;',len(differences),'differences')
    return bool(differences)

if __name__=='__main__':raise SystemExit(main())
