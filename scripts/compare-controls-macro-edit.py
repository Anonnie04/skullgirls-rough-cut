"""Compare the original shortcut combination editing branch in FUN_00684a50.
Input selection, settings access and scene services are fixture boundaries.
Native parser, set edits, serializer and write orchestration execute unchanged.
"""
import argparse
import hashlib
import itertools
import json
import shlex
from pathlib import Path
import struct
import subprocess
import sys

DIGEST = 'c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'
SLOTS = (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 9, 11, 13, 14, 15, 16, 17, 18, 19)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, required=True)
    parser.add_argument('--test', type=Path, required=True)
    parser.add_argument('--module-dir', type=Path)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_ESP, UC_X86_REG_EIP
    raw = args.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        parser.error('Original executable differs from pinned build')
    pe = pefile.PE(data=raw)
    uc = Uc(UC_ARCH_X86, UC_MODE_32)
    image = pe.OPTIONAL_HEADER
    uc.mem_map(image.ImageBase, (image.SizeOfImage + 4095) & ~4095)
    uc.mem_write(image.ImageBase, pe.get_memory_mapped_image())
    uc.mem_map(0, 4096)
    uc.mem_map(0x2000000, 0x200000)
    stop, stack, heap = 0x2000000, 0x20f0000, 0x2100000
    word = lambda a: struct.unpack('<I', uc.mem_read(a, 4))[0]
    put = lambda a, v: uc.mem_write(a, struct.pack('<I', v & 0xffffffff))

    def allocate(size):
        nonlocal heap
        address = heap
        heap += (size + 31) & ~31
        if heap >= 0x2200000:
            raise RuntimeError('Native allocation fixture exhausted')
        return address

    def read_string(address):
        length = word(address + 16)
        target = word(address) if word(address + 20) > 15 else address
        return bytes(uc.mem_read(target, length)).decode('utf-8')

    def set_string(address, value):
        data = value if isinstance(value, bytes) else value.encode('utf-8')
        uc.mem_write(address, bytes(24))
        put(address + 16, len(data))
        put(address + 20, 15 if len(data) < 16 else len(data))
        target = address if len(data) < 16 else allocate(len(data) + 1)
        if target != address:
            put(address, target)
        uc.mem_write(target, data + b'\0')

    def native_return(value=None, popped=0):
        sp = uc.reg_read(UC_X86_REG_ESP)
        destination = word(sp)
        uc.reg_write(UC_X86_REG_ESP, sp + 4 + popped)
        if value is not None:
            uc.reg_write(UC_X86_REG_EAX, value)
        uc.reg_write(UC_X86_REG_EIP, destination)

    reads, writes, animations, texts, pending, formatted = [], [], [], [], None, ''
    settings = {}
    game = 0x2001000

    def flush():
        nonlocal pending
        if pending is None: return
        key, record = pending
        value=bytes(uc.mem_read(record+8,128)).split(b'\0')[0].decode('utf-8')
        if word(record)!=0 or uc.mem_read(record+4,1)[0]!=1:raise RuntimeError('Unexpected write metadata')
        settings[key]=value; writes.append((key,value));pending=None

    def service(machine, address, size, data):
        nonlocal pending, formatted
        sp=uc.reg_read(UC_X86_REG_ESP)
        if address in (0x44ddf0,0x6cd15c):native_return(allocate(word(sp+4)))
        elif address==0x6f8ff9:native_return(0x2009000)
        elif address==0x4586d0:native_return(0x200a000)
        elif address==0x454e70:native_return(8)
        elif address==0x458370:native_return(224)
        elif address==0x455f20:native_return(attack & 0xffffffff)
        elif address==0x456160:native_return(int(clear))
        elif address==0x51e9f0:native_return(0,4)
        elif address==0x55f850:
            if uc.reg_read(UC_X86_REG_ECX)!=game+0x2afc:raise RuntimeError('Unexpected read store')
            key=read_string(word(sp+4));reads.append(key)
            if key in settings:set_string(word(sp+8),settings[key])
            native_return(int(key in settings),8)
        elif address==0x55fca0:
            flush()
            if uc.reg_read(UC_X86_REG_ECX)!=game+0x2afc:raise RuntimeError('Unexpected write store')
            key=read_string(word(sp+4));record=allocate(256);uc.mem_write(record,bytes(256))
            pending=(key,record);native_return(record,4)
        elif address==0x6b2580:
            name=bytes(uc.mem_read(word(sp+4),64)).split(b'\0')[0].decode('ascii')
            animations.append((name,word(sp+8),word(sp+12)))
            native_return(177,0x54)
        elif address==0x6850e2:
            formatted=read_string(uc.reg_read(UC_X86_REG_EAX))
        elif address==0x6b19f0:
            if read_string(word(sp+4))!='ChoiceTxt':raise RuntimeError('Unexpected text target')
            native_return(0,4)
        elif address==0x6ae360:native_return(0x2008000,4)
        elif address==0x6aa7b0:
            texts.append(bytes(uc.mem_read(word(sp+4),128)).split(b'\0')[0].decode('utf-8'))
            native_return(1,8)
        else:native_return()

    for address in (0x44ddf0,0x6cd15c,0x6cd2a4,0x6cd068,0x6f8ff9,0x4586d0,0x454e70,
                    0x458370,0x455f20,0x456160,0x51e9f0,0x55f850,0x55fca0,0x6b2580,
                    0x6850e2,0x6b19f0,0x6ae360,0x6aa7b0):
        uc.hook_add(UC_HOOK_CODE,service,begin=address,end=address)

    def run(function, ecx, edx, arguments=()):
        put(stack, stop)
        for index, value in enumerate(arguments):
            put(stack + 4 + index * 4, value)
        uc.reg_write(UC_X86_REG_ESP, stack)
        uc.reg_write(UC_X86_REG_ECX, ecx)
        uc.reg_write(UC_X86_REG_EDX, edx)
        try:
            uc.emu_start(function, stop, count=1000000)
        except Exception:
            print(f'Native failure at {uc.reg_read(UC_X86_REG_EIP):08x}, function {function:08x}')
            raise
        if uc.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError(f'Original {function:x} did not return at {uc.reg_read(UC_X86_REG_EIP):x}, case {case}')

    cases=list(itertools.product(range(2),range(2),(-1,0,1,2,3,4,5,6,12),range(2),range(2),range(2),range(2),
        (None,'','-999','{lk}{mp}','{mp}{hk}','{lp}','{lp}{lp}','{hk}{lp}','invalid','alp}}{mp','{LP}', '{lp}{mp}{hp}{lk}{mk}{hk}')))
    payload=[]
    for player,macro,attack,clear,started,dirty,pane_dirty,previous in cases:
        payload.append(' '.join(['A',*map(str,(player,macro,attack,clear,started,dirty,pane_dirty,int(previous is not None))),
                                json.dumps(previous or '')])+'\n')
    output=subprocess.run([str(args.test.resolve()),'--probe'],input=''.join(payload),text=True,capture_output=True,
                          check=True,timeout=120).stdout.splitlines()
    if len(output)!=len(cases):raise RuntimeError('Missing ported edit results')
    failures=[]
    for case,line in zip(cases,output):
        player,macro,attack,clear,started,dirty,pane_dirty,previous=case
        heap=0x2100000
        reads,writes,animations,texts,pending,formatted=[],[],[],[],None,''
        key='OPT_STR_MACRO'+str(macro+1)+str(player)
        settings={} if previous is None else {key:previous}
        uc.mem_write(0x842000,bytes(0x400))
        uc.mem_write(0x2009000,bytes(256));uc.mem_write(0x200a000,bytes([1])*32)
        handler,panes,row,glyphs,instances=allocate(0x200),allocate(0xd8),allocate(0xf4),allocate(8),allocate(8)
        for address,size in ((handler,0x200),(panes,0xd8),(row,0xf4),(glyphs,8),(instances,8)):uc.mem_write(address,bytes(size))
        put(handler+0x1c,game);put(handler+0x60,panes);put(handler+0x6c,2);put(handler+0x70,0)
        uc.mem_write(handler+0x116+player,bytes((started,)));uc.mem_write(handler+0xdd,bytes((dirty,)))
        pane=panes+player*0x6c
        put(pane,row);put(pane+4,row+0xf4);put(pane+0x10,instances);put(pane+0x14,instances+8)
        uc.mem_write(pane+0x44,b'\x01');uc.mem_write(pane+0x47,bytes((pane_dirty,)))
        put(row,1);set_string(row+0xac,'OPT_STR_SHORTCUT'+str(macro+1));put(row+0xe0,-7)
        put(0xc601e8,glyphs)
        vectors=(0x842218+player*0x170+macro*12,0x842160+player*0x170+macro*12)
        for vector,values in zip(vectors,((9,8),(8,9))):
            buffer=allocate(64)
            for i,value in enumerate(values):put(buffer+i*4,value)
            put(vector,buffer);put(vector+4,buffer+8);put(vector+8,buffer+64)
        run(0x684a50,handler,0);flush()
        edited=bool(animations);changed=bool(writes)
        highlight=word(row+0xe0);highlight=highlight if highlight<0x80000000 else highlight-0x100000000
        actual=[str(uc.mem_read(handler+0x116+player,1)[0]),str(uc.mem_read(handler+0x118+player,1)[0]),
            str(uc.mem_read(handler+0xdd,1)[0]),str(uc.mem_read(pane+0x47,1)[0]),str(highlight),str(int(edited)),str(int(changed)),
            reads[0] if reads else '',formatted,str(int(key in settings)),settings.get(key,'')]
        for vector in vectors:
            values=[word(address) for address in range(word(vector),word(vector+4),4)]
            actual.extend(map(str,(len(values),*values)))
        if reads!=([key] if edited else []) or animations!=([('ChoiceHighlightOn',10,39)] if edited else []) or texts!=([formatted] if changed else []):
            raise RuntimeError(f'Unexpected edit service calls: {case} {reads} {animations} {texts}')
        expected=shlex.split(line)
        if actual!=expected:failures.append({'case':case,'original':actual,'ported':expected})
    report={'original_sha256':DIGEST,'test_sha256':hashlib.sha256(args.test.read_bytes()).hexdigest(),
            'cases':len(cases),'mismatches':len(failures),'failures':failures}
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'Controls macro editing: {len(cases)} cases, {len(failures)} mismatches')
    if failures:raise SystemExit(1)


if __name__=='__main__':main()
