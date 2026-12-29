"""Compare fresh ordered link selection with original 004985C0/00499980 instructions."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct
import subprocess
import sys

from original_commands import install_condition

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
    from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_EBP, UC_X86_REG_EDI, UC_X86_REG_EIP, UC_X86_REG_ESI
    raw = args.exe.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SHA256
    pe = pefile.PE(data=raw)
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    cpu.mem_map(pe.OPTIONAL_HEADER.ImageBase, (pe.OPTIONAL_HEADER.SizeOfImage+4095)&~4095)
    cpu.mem_write(pe.OPTIONAL_HEADER.ImageBase, pe.get_memory_mapped_image())
    entity, stack = 0x2100000, 0x211f000
    cpu.mem_map(entity, 0x20000)
    def put(addr, fmt, *values):
        cpu.mem_write(addr, struct.pack('<'+fmt, *values))
    move, pointers, flags, samples = entity+0x600, entity+0x800, entity+0x900, entity+0x5000
    put(entity+0x3b4, '4I', samples, samples+64*28, samples+64*28, 63)
    put(entity+0x2ec, 'I', move)
    put(entity+0x394, 'I', flags)
    put(entity+0x2d4, 'II', entity, entity+0x3100)
    put(entity+0x38*4, 'f', 1)
    put(entity+0x1b*4, 'f', 1)
    def scan(start, end):
        cpu.reg_write(UC_X86_REG_ESP, stack-0x800)
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_EDI, entity)
        cpu.emu_start(start, end, count=50000)
        assert cpu.reg_read(UC_X86_REG_EIP) == end
    rng = random.Random(0x4985c0)
    cases, expected = [], []
    for _ in range(1024):
        count = rng.randrange(1, 9)
        links = [(rng.choice((0,1,4,5)), rng.randrange(21), rng.choice((0,2,4,6,8,9)), rng.randrange(7))
                 for _ in range(count)]
        history = [(rng.randrange(9), rng.randrange(64) if rng.randrange(3)==0 else 0) for _ in range(64)]
        put(entity+0x366, 'B', 0)
        put(flags, 'I', 0)
        put(move+2, 'HII', count, 0, pointers)
        for i, (kind, buffer, direction, button) in enumerate(links):
            buttons = [10]*15
            if button < 6:
                buttons[button] = 0
            condition = dict(window=1, buffer=buffer, flags=kind, reject=None,
                steps=[dict(directions=[direction,10,10], buttons=buttons, hold=0, invert=False, tests=[])])
            node = entity+0x5800+i*1024
            install_condition(cpu, node, condition, buffered=True)
            put(pointers+i*4, 'I', node)
        for age, (direction, pressed) in enumerate(history):
            buttons = [0 if pressed & (1<<i) else 4 for i in range(6)] + [4]*9
            put(samples+(63-age)*28, '18B10x', direction,10,10,*buttons)
        scan(0x49876d, 0x498ab1)
        scan(0x499ef5, 0x499fa1)
        choice = cpu.reg_read(UC_X86_REG_ESI)
        expected.append(choice if choice<count else -1)
        cases.append([count, *[v for link in links for v in link], *[v for sample in history for v in sample]])
    encoded = ''.join(' '.join(map(str, case))+'\n' for case in cases).encode()
    actual = list(map(int, subprocess.check_output([args.runner,'--select'],input=encoded).split()))
    differences = [dict(case=i, original=e, host=h) for i,(e,h) in enumerate(zip(expected,actual,strict=True)) if e!=h]
    report = dict(original_sha256=SHA256, host_sha256=hashlib.sha256(args.runner.read_bytes()).hexdigest(),
                  cases=len(cases), differences=differences, inputs_sha256=hashlib.sha256(encoded).hexdigest(),
                  scope='Fresh scan: ordinary order, flag-1 buffered priority and equal-age ties. Excludes frozen latches and target permission gates.')
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(len(cases),'cases;',len(differences),'differences')
    return bool(differences)


if __name__ == '__main__':
    raise SystemExit(main())
