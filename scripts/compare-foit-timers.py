"""Compare all five record countdowns with original 0049B931..0049BA07."""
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
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--exe', type=Path, required=True)
    cli.add_argument('--runner', type=Path, required=True)
    cli.add_argument('--module-dir', type=Path, required=True)
    cli.add_argument('--out', type=Path, required=True)
    args = cli.parse_args()
    sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_XMM4, UC_X86_REG_EIP
    raw = args.exe.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA256
    pe = pefile.PE(data=raw)
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(pe.OPTIONAL_HEADER.ImageBase, (pe.OPTIONAL_HEADER.SizeOfImage+4095)&~4095)
    cpu.mem_write(pe.OPTIONAL_HEADER.ImageBase, pe.get_memory_mapped_image())
    actor = 0x2100000
    cpu.mem_map(actor, 0x1000)
    slots = (0x80,0x81,0x82,0x89,0x8a)
    values = (0.,-0.,.1,-.1,.999,-.999,1.,-1.,1.99,-1.99,99.,-99.,16777216.)
    rng = random.Random(0x49b931)
    cases, expected = [], []
    for i in range(1024):
        row = [struct.unpack('<I',struct.pack('<f',values[(i+j)%len(values)] if i<100 else rng.uniform(-500,500)))[0]
               for j in range(5)]
        for slot,bits in zip(slots,row):
            cpu.mem_write(actor+slot*4,struct.pack('<I',bits))
        cpu.reg_write(UC_X86_REG_ESI,actor)
        cpu.reg_write(UC_X86_REG_XMM4,0)
        cpu.emu_start(0x49b931,0x49ba07,count=1000)
        assert cpu.reg_read(UC_X86_REG_EIP)==0x49ba07
        cases.append(row)
        expected.append([struct.unpack('<I',cpu.mem_read(actor+slot*4,4))[0] for slot in slots])
    encoded = ''.join(' '.join(map(str,row))+'\n' for row in cases).encode()
    actual = [list(map(int,line.split())) for line in subprocess.check_output([args.runner,'--timers'],input=encoded).splitlines()]
    differences = [dict(case=i, original=e, host=h) for i,(e,h) in enumerate(zip(expected,actual,strict=True)) if e!=h]
    report = dict(original_sha256=SHA256,host_sha256=hashlib.sha256(args.runner.read_bytes()).hexdigest(),
                  cases=len(cases),differences=differences,inputs_sha256=hashlib.sha256(encoded).hexdigest(),
                  scope='All five post-record signed countdowns; positive/negative, zero, fractional and large finite values.')
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(len(cases),'cases;',len(differences),'differences')
    return bool(differences)


if __name__ == '__main__':
    raise SystemExit(main())
