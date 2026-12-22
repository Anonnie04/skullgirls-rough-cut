"""Compare the original pad-defaults orchestration, table resets and writes.

Runs FUN_00526220, FUN_0052ffe0, FUN_0052f8b0 and FUN_00453b60 natively.
Settings lookup supplies writable records; the original code writes their type,
save flag and text. Allocation/free, logging and stack-cookie checks are supplied.
FUN_0052a520/FUN_00527d50 are recorded at their call boundaries, not executed:
this does not establish that device mappings, persistence or UI refresh work.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import shlex
import struct
import subprocess
import sys

DIGEST = 'c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509'
# FUN_00453b60 offsets, in the public action traversal order.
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
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP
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

    def string(address):
        length = word(address + 16)
        data = word(address) if word(address + 20) > 15 else address
        if length > 10000:
            raise RuntimeError('Malformed native string')
        return bytes(uc.mem_read(data, length)).decode('latin1')

    def native_return(value=None, popped=0):
        sp = uc.reg_read(UC_X86_REG_ESP)
        destination = word(sp)
        uc.reg_write(UC_X86_REG_ESP, sp + 4 + popped)
        if value is not None:
            uc.reg_write(UC_X86_REG_EAX, value)
        uc.reg_write(UC_X86_REG_EIP, destination)

    records, writes, calls, pending = {}, [], [], None

    def flush():
        nonlocal pending
        if pending is None:
            return
        key, record = pending
        text = bytes(uc.mem_read(record + 8, 64)).split(b'\0')[0].decode('latin1')
        writes.append([key, text, word(record), uc.mem_read(record + 4, 1)[0]])
        pending = None

    def service(machine, address, size, data):
        nonlocal pending
        sp = uc.reg_read(UC_X86_REG_ESP)
        if address == 0x44ddf0:
            native_return(allocate(word(sp + 4)))
        elif address in (0x6cd2a4, 0x6cd068, 0x4b7980):
            native_return()
        elif address == 0x55fca0:
            flush()
            key = string(word(sp + 4))
            if key not in records:
                records[key] = allocate(128)
                uc.mem_write(records[key], b'\xcc' * 128)
            pending = (key, records[key])
            native_return(records[key], 4)
        elif address in (0x52a520, 0x527d50):
            flush()
            calls.append((10 if address == 0x52a520 else 20) + uc.reg_read(UC_X86_REG_ECX))
            native_return()

    for address in (0x44ddf0, 0x6cd2a4, 0x6cd068, 0x4b7980, 0x55fca0, 0x52a520, 0x527d50):
        uc.hook_add(UC_HOOK_CODE, service, begin=address, end=address)
    # Original PAD static initializer, stopping before atexit registration.
    uc.reg_write(UC_X86_REG_ESP, stack)
    uc.emu_start(0x4216d0, 0x4216eb, count=20)
    if uc.reg_read(UC_X86_REG_EIP) != 0x4216eb or string(0x845298) != 'PAD':
        raise RuntimeError('Original PAD suffix initialization failed')

    codes = (38, 40, 37, 39, 65, 83, 68, 90, 88, 67, 13, 70, 86, 71, 72, 66, 0, 223, 224, 999)
    cases = [(*case, 0) for case in itertools.product(range(2), range(2), range(20), codes, range(2))]
    cases += [(player, slot, 0, code, 1, 1) for player, slot, code in itertools.product(range(2), range(2), codes)]
    payload = ''.join('d ' + ' '.join(map(str, case)) + '\n' for case in cases)
    result = subprocess.run([str(args.test.resolve()), '--probe'], input=payload, text=True,
                            capture_output=True, check=True, timeout=60)
    output = result.stdout.splitlines()
    if len(output) != len(cases):
        raise RuntimeError('Missing ported default results')
    failures = []
    for case, line in zip(cases, output):
        player, slot, selected, code, gamepad, fill = case
        fields = shlex.split(line)
        count = int(fields[0])
        expected_writes = [fields[i:i + 2] + [0, 1] for i in range(1, count * 2 + 1, 2)]
        remaining = list(map(int, fields[count * 2 + 1:]))
        if len(remaining) != 164:
            raise RuntimeError('Malformed table/apply result')
        heap, records, writes, calls, pending = 0x2100000, {}, [], [], None
        for bank, base in enumerate((0x8420c0, 0x842178)):
            for side in range(2):
                for index, native_slot in enumerate(SLOTS):
                    flag, value = index % 2, 1000 + bank * 2000 + side * 1000 + index
                    if bank == 0 and side == 1 and (fill or index == selected):
                        flag, value = gamepad, code
                    address = base + side * 0x170 + native_slot * 8
                    put(address, flag)
                    put(address + 4, value)
        put(0x842628 + player * 4, slot)
        put(stack, stop)
        uc.reg_write(UC_X86_REG_ESP, stack)
        uc.reg_write(UC_X86_REG_ECX, player)
        uc.emu_start(0x526220, stop, count=1000000)
        if uc.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError('Original defaults function did not return')
        flush()
        tables = []
        for base in (0x8420c0, 0x842178):
            for side in range(2):
                for native_slot in SLOTS:
                    address = base + side * 0x170 + native_slot * 8
                    tables.extend((int(uc.mem_read(address, 1)[0] != 0), word(address + 4)))
        if writes != expected_writes or tables + calls != remaining:
            failures.append({'case': case, 'original': [writes, tables, calls],
                             'ported': [expected_writes, remaining[:160], remaining[160:]]})
    report = {'original_sha256': DIGEST,
              'test_sha256': hashlib.sha256(args.test.read_bytes()).hexdigest(),
              'cases': len(cases), 'mismatches': len(failures), 'failures': failures}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f"Controls defaults: {len(cases)} cases, {len(failures)} mismatches")
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
