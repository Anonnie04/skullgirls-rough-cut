"""Compare original shortcut combination parsing and serialization.
Executes FUN_00523ba0/FUN_00523e50, including native strtok and set insertion.
Only allocation/free, cookie checks and CRT thread storage are supplied.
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

    settings, alternate_settings, reads = {}, {}, []
    game = 0x2001000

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

    def service(machine, address, size, data):
        sp = uc.reg_read(UC_X86_REG_ESP)
        if address in (0x44ddf0, 0x6cd15c): native_return(allocate(word(sp + 4)))
        elif address == 0x6f8ff9: native_return(0x2009000)
        else: native_return()

    for address in (0x44ddf0, 0x6cd15c, 0x6cd2a4, 0x6cd068, 0x6f8ff9):
        uc.hook_add(UC_HOOK_CODE, service, begin=address, end=address)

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
            raise RuntimeError(f'Original {function:x} did not return')

    tokens = (b'lp',b'mp',b'hp',b'lk',b'mk',b'hk')
    texts = [b'',b'}',b'{{lp}}',b'{lp',b'lp}',b'alp}',b'{LP}',b'{lp}\0{hk}',b'\0{lp}',b'{lp\0}{hk}']
    for size in range(7):
        texts.extend(b''.join(b'{'+t+b'}' for t in order) for order in itertools.permutations(tokens,size))
    for prefix,token,suffix in itertools.product((b'',b'{',b'x',b' ',b'{{',b'}',b'}}{',b'\0'),tokens,
            (b'',b'}',b'}}',b' ',b' }',b'}junk',b'}{hp}',b'\0{hk}')):
        texts.append(prefix+token+suffix)
    texts.extend(bytes((byte,))+token+b'}' for byte,token in itertools.product(range(256),tokens))
    for a,b,separator in itertools.product(tokens,tokens,(b'',b'}',b'}}',b'} ',b'}{',b'}x',b'}\0')):
        texts.append(b'{'+a+separator+b+b'}')
    texts += [b'{lp}'*30,b'{unknown}{mk}{nope}{mp}',b'{lp}{lp}{hk}{lp}',b'X'*128+b'{lk}',
              'ボタン{lp}{hk}'.encode('utf-8')]
    cases=[]
    for i,text in enumerate(texts):
        buttons=[bit for bit in range(6) if i & (1<<bit)]
        buttons += ([],[6],[0xffffffff],[6,9,100,0xffffffff])[i%4]
        cases.append((text,buttons))
    payload=[' '.join(['a',text.hex() or '-',str(len(buttons)),*map(str,buttons)])+'\n' for text,buttons in cases]
    output=subprocess.run([str(args.test.resolve()),'--probe'],input=''.join(payload),text=True,
                          capture_output=True,check=True,timeout=120).stdout.splitlines()
    if len(output)!=len(cases): raise RuntimeError('Missing ported macro results')

    def set_values(tree):
        head=word(tree)
        values=[]
        def visit(node):
            if node==head:return
            if uc.mem_read(node+13,1)[0]!=0:raise RuntimeError('Unexpected native tree sentinel')
            visit(word(node));values.append(word(node+16));visit(word(node+8))
        visit(word(head+4))
        if len(values)!=word(tree+4):raise RuntimeError('Tree size mismatch')
        return values

    def fixture_set(values):
        values=sorted(set(values));tree,head=allocate(8),allocate(20)
        uc.mem_write(head,bytes(20));put(tree,head);put(tree+4,len(values))
        uc.mem_write(head+12,b'\x01\x01')
        nodes=[allocate(20) for _ in values]
        put(head,nodes[0] if nodes else head);put(head+4,nodes[0] if nodes else head);put(head+8,nodes[-1] if nodes else head)
        for i,(node,value) in enumerate(zip(nodes,values)):
            uc.mem_write(node,bytes(20));put(node,head);put(node+4,nodes[i-1] if i else head)
            put(node+8,nodes[i+1] if i+1<len(nodes) else head);put(node+16,value)
        return tree

    failures=[]
    for (text,buttons),line in zip(cases,output):
        heap=0x2100000
        uc.mem_write(0x2009000,bytes(256))
        source,tree,formatted,explicit=allocate(24),allocate(8),allocate(24),allocate(24)
        set_string(source,text)
        run(0x523ba0,tree,source)
        source_data=word(source) if word(source+20)>15 else source
        if word(source+16)!=len(text) or bytes(uc.mem_read(source_data,len(text)))!=text:
            raise RuntimeError('Native parser mutated its source string')
        values=set_values(tree)
        if any(v>5 for v in values):raise RuntimeError('Unexpected parsed button')
        run(0x523e50,formatted,tree)
        manual=fixture_set(buttons)
        run(0x523e50,explicit,manual)
        if set_values(tree)!=values or set_values(manual)!=sorted(set(buttons)):
            raise RuntimeError('Native serializer mutated its set')
        actual=[str(sum(1<<v for v in values)),read_string(formatted),read_string(explicit)]
        expected=shlex.split(line)
        if actual!=expected: failures.append({'text_hex':text.hex(),'buttons':buttons,'original':actual,'ported':expected})
    report={'original_sha256':DIGEST,'test_sha256':hashlib.sha256(args.test.read_bytes()).hexdigest(),
            'cases':len(cases),'mismatches':len(failures),'failures':failures}
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'Controls macro strings: {len(cases)} cases, {len(failures)} mismatches')
    if failures:raise SystemExit(1)


if __name__=='__main__':main()
