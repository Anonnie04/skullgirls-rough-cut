"""Compare Controls binding-choice remap/publication callback chain.
Runs original FUN_00678090, classification, mappers and publication.
Settings application and scene refresh are observed service boundaries.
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

    settings, alternate_settings, events, pending = {}, {}, [], None
    writes, snapshots = [], []
    game = 0x2001000
    sound = ''

    def read_string(address):
        length = word(address + 16)
        target = word(address) if word(address + 20) > 15 else address
        return bytes(uc.mem_read(target, length)).decode('utf-8')

    def set_string(address, value):
        data = value.encode('utf-8')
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

    def cstring(address):
        data = bytearray()
        while uc.mem_read(address + len(data), 1) != b'\0':
            data += uc.mem_read(address + len(data), 1)
            if len(data) > 4096: raise RuntimeError('Unterminated string')
        return data.decode('utf-8')

    def flush():
        nonlocal pending
        if pending is None: return
        alternate, key, record = pending
        if word(record) != 0 or uc.mem_read(record + 4, 1)[0] != 1:
            raise RuntimeError('Unexpected stored type/save flag')
        value = cstring(record + 8)
        (alternate_settings if alternate else settings)[key] = value
        writes.append((key, value))
        pending = None

    def service(machine, address, size, data):
        nonlocal pending, sound
        sp = uc.reg_read(UC_X86_REG_ESP)
        if address == 0x44ddf0: native_return(allocate(word(sp + 4)))
        elif address == 0x5bae70:
            output = uc.reg_read(UC_X86_REG_ECX)
            value = word(uc.reg_read(UC_X86_REG_EDX))
            set_string(output, str(value if value < 0x80000000 else value - 0x100000000))
            native_return(output)
        elif address == 0x55fca0:
            flush()
            source = uc.reg_read(UC_X86_REG_ECX)
            if source not in (game + 0x2aec, game + 0x2afc): raise RuntimeError(f'Unexpected store {source:x}')
            key = read_string(word(sp + 4))
            record = allocate(512)
            uc.mem_write(record, bytes(512))
            pending = (source == game + 0x2afc, key, record)
            events.append(('write', key))
            native_return(record, 4)
        elif address == 0x6b2580:
            events.append(('animation', cstring(word(sp + 4))))
            native_return(0, 0x54)
        elif address == 0x6b19f0:
            if read_string(word(sp + 4)) != 'ChoiceOptTxt': raise RuntimeError('Unexpected text target')
            native_return(0, 4)
        elif address == 0x6ae360: native_return(0x2008000, 4)
        elif address in (0x5b9800, 0x6740e0):
            flush()
            snapshots.extend((word(row + 0xdc), uc.mem_read(pane + 0x67, 1)[0]))
            if address == 0x5b9800:
                events.append(('apply-settings', ''))
                native_return()
            else:
                if word(sp + 4) != player: raise RuntimeError('Unexpected refresh player')
                events.append(('refresh-choices', str(player)))
                put(row + 0xdc, 99)
                native_return(None, 4)
        elif address == 0x6aa7b0:
            events.append(('raw-text', cstring(word(sp + 4))))
            native_return(1, 8)
        elif address == 0x6aa9f0:
            events.append(('localized-text', cstring(word(sp + 4))))
            native_return(1, 4)
        elif address == 0x5d4900:

            try: name = cstring(uc.reg_read(UC_X86_REG_ECX))
            except Exception:
                print('Audio lookup', hex(uc.reg_read(UC_X86_REG_ECX)), hex(word(sp)), case)
                raise
            if name != 'MenuSFX': sound = name
            native_return(0)
        elif address == 0x5ba330:
            if word(sp + 8) != 0x80: raise RuntimeError('Unexpected audio flags')
            events.append(('audio', sound))
            native_return(0, 8)
        else: native_return()

    for address in (0x44ddf0, 0x6cd2a4, 0x6cd068, 0x531690, 0x6cd795, 0x55fca0,
                    0x6b2580, 0x6b19f0, 0x6ae360, 0x6aa9f0, 0x5d4900, 0x5ba330, 0x5bae70, 0x4573b0, 0x5b9800, 0x6740e0, 0x6aa7b0):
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

    for start, end, address, suffix in ((0x4216d0, 0x4216eb, 0x845298, 'PAD'),
                                      (0x421700, 0x42171b, 0x845320, 'KEY')):
        uc.reg_write(UC_X86_REG_ESP, stack)
        uc.emu_start(start, end, count=20)
        if uc.reg_read(UC_X86_REG_EIP) != end or read_string(address) != suffix:
            raise RuntimeError('Original suffix initialization failed')
    keywords = ['OPT_STR_' + x for x in ('UP','DOWN','LEFT','RIGHT','LP','MP','HP','LK','MK','HK','START','SELECT','SHORTCUT1','SHORTCUT2')]
    values = ['Button ' + str(i) for i in range(1,21)]
    values += ['{' + x + '}' for x in ('btn1','btn2','btn3','btn4','dpad_up','dpad_down','dpad_left','dpad_right',
        'analog_up','analog_down','analog_left','analog_right','l1','l2','r1','r2','start','select')]
    values += ['DUp','DDown','DLeft','DRight','AUp','ADown','ALeft','ARight','RAUp','RADown',
               'A Key','Return Key','UNMAPPED Key','INVALID Button','UNMAPPED Button','', 'Unknown', 'button 1', 'ボタン']
    cases = [(p, 0, True, 0, 0, 1, k, v, (0,1), (0,1), i % 4)
        for (p,k), (i,v) in itertools.product(itertools.product(range(2), keywords), enumerate(values))]
    for player, visible, flags, pads, slots, value in itertools.product(range(2), (False,True), range(32),
            ((0,1),(-1,1),(0,-1),(-1,-1)), ((0,1),(1,0)), ('Button 1','A Key','UNMAPPED Button','{l1}')):
        cases.append((player, 0, visible, flags, 0, 1, 'OPT_STR_SHORTCUT1', value, pads, slots, flags % 4))
    for player, input_kind, request in itertools.product(range(2), (0,2), (0,2,0xffffffff)):
        cases.append((player,input_kind,True,0,0,request,'OPT_STR_SHORTCUT2','Button 5',(0,1),(1,0),0))

    def table_fixture(seed):
        tables = [[[(side + bank + i) % 2, 300 + side * 80 + bank * 40 + i] for i in range(20)]
                  for side in range(2) for bank in range(2)]
        if seed == 1:
            for table in tables:
                for i in (0,4,8,16,19): table[i][1] = 12 if tables.index(table) % 2 else 65
        elif seed == 2:
            for side in range(2):
                tables[side*2][0][1] = 65
                tables[side*2][8][1] = 65
                tables[side*2+1][16][1] = 12
                tables[side*2+1][19][1] = 12
        elif seed == 3:
            for table in tables:
                for binding in table: binding[1] = 0
        return tables

    payload = []
    for player,input_kind,visible,flags,selected,requested,keyword,value,pads,slots,seed in cases:
        fields = ['B', str(player), str(input_kind), str(int(visible)), str(flags), str(selected), str(requested),
                  json.dumps(keyword), '2', '"Previous"', json.dumps(value,ensure_ascii=False),
                  *map(str,pads), *map(str,slots), *[str(v) for t in table_fixture(seed) for b in t for v in b]]
        payload.append(' '.join(fields) + '\n')
    output = subprocess.run([str(args.test.resolve()), '--probe'], input=''.join(payload),encoding='utf-8',
                            capture_output=True,check=True,timeout=120).stdout.splitlines()
    if len(output) != len(cases): raise RuntimeError('Missing ported callback results')
    failures = []
    signed = lambda v: v if v < 0x80000000 else v - 0x100000000
    for case,line in zip(cases,output):
        player,input_kind,visible,flags,selected,requested,keyword,value,pads,slots,seed = case
        heap, settings, alternate_settings, events, pending, sound, writes, snapshots = 0x2100000, {}, {}, [], None, '', [], []
        handler, panes, row, vector, instances = allocate(0x200),allocate(0xd8),allocate(0xf4),allocate(48),allocate(8)
        uc.mem_write(handler,bytes(0x200)); uc.mem_write(panes,bytes(0xd8)); uc.mem_write(row,bytes(0xf4)); uc.mem_write(instances,bytes(8))
        put(0xc5ea4c,game)
        put(handler+0x1c,game); put(handler+0x40,15); put(handler+0x60,panes)
        put(handler+0xf8+player*4,input_kind)
        uc.mem_write(handler+0xdc,bytes((int(bool(flags&8)),)*2))
        pane = panes + player*0x6c
        put(pane,row); put(pane+4,row+0xf4); put(pane+0x10,instances); put(pane+0x14,instances+(8 if visible else 0))
        uc.mem_write(pane+0x47,bytes((int(bool(flags&8)),))); uc.mem_write(pane+0x67,bytes((int(bool(flags&16)),)))
        put(row,1); set_string(row+0x7c,''); set_string(row+0xac,keyword)
        set_string(vector,'Previous'); set_string(vector+24,value)
        put(row+0xc4,vector); put(row+0xc8,vector+48); put(row+0xcc,vector+48); put(row+0xdc,selected)
        uc.mem_write(row+0xe4,bytes((int(bool(flags&4)),0,(flags>>1)&1,flags&1)))
        uc.mem_write(0xc5ea4b,b'\0')
        tables = table_fixture(seed)
        for side in range(2):
            put(0x842000+side*4,pads[side]); put(0x842628+side*4,slots[side])
            for bank,base in enumerate((0x8420c0,0x842178)):
                for index,native_slot in enumerate(SLOTS):
                    flag,code = tables[side*2+bank][index]
                    put(base+side*0x170+native_slot*8,flag); put(base+side*0x170+native_slot*8+4,code)
        run(0x678090,handler,0,(row,0,player,requested)); flush()
        actual = [str(signed(word(row+0xdc))),str(uc.mem_read(handler+0xdc,1)[0]),str(uc.mem_read(handler+0xdd,1)[0]),
            str(uc.mem_read(pane+0x47,1)[0]),str(uc.mem_read(pane+0x67,1)[0]),str(len(events)),*[v for pair in events for v in pair]]
        for source in (settings,alternate_settings): actual += [str(len(source)),*[v for pair in sorted(source.items()) for v in pair]]
        actual += [str(len(writes)),*[v for pair in writes for v in pair]]
        for side in range(2):
            for base in (0x8420c0,0x842178):
                for native_slot in SLOTS:
                    address=base+side*0x170+native_slot*8
                    actual += [str(int(uc.mem_read(address,1)[0]!=0)),str(signed(word(address+4)))]
        actual += [str(len(snapshots)),*map(str,snapshots)]
        expected=shlex.split(line)
        if actual != expected: failures.append({'case':case,'original':actual,'ported':expected})
    report={'original_sha256':DIGEST,'test_sha256':hashlib.sha256(args.test.read_bytes()).hexdigest(),
            'cases':len(cases),'mismatches':len(failures),'failures':failures}
    args.report.parent.mkdir(parents=True,exist_ok=True)
    args.report.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(f'Controls binding choices: {len(cases)} cases, {len(failures)} mismatches')
    if failures: raise SystemExit(1)


if __name__=='__main__': main()
