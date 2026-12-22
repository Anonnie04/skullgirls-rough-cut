"""Compare explicit-code Controls mappers FUN_00454830/FUN_00457bf0.
Original lookup and swap bodies execute; allocation/logging/cookie are services.
"""
import argparse
import hashlib
import itertools
import json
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

    def service(machine, address, size, data):
        sp = uc.reg_read(UC_X86_REG_ESP)
        if address == 0x44ddf0:
            uc.reg_write(UC_X86_REG_EAX, allocate(word(sp + 4)))
        uc.reg_write(UC_X86_REG_ESP, sp + 4)
        uc.reg_write(UC_X86_REG_EIP, word(sp))

    for address in (0x44ddf0, 0x6cd2a4, 0x6cd068, 0x531690, 0x4573b0):
        uc.hook_add(UC_HOOK_CODE, service, begin=address, end=address)

    actions = ('D-Pad Up', 'D-Pad Down', 'D-Pad Left', 'D-Pad Right',
               'Analog Up', 'Analog Down', 'Analog Left', 'Analog Right',
               'Light Punch', 'Medium Punch', 'Hard Punch', 'Light Kick',
               'Medium Kick', 'Hard Kick', 'Start Button', 'Select Button',
               'Macro 1', 'Macro 2', 'Right Analog Up', 'Right Analog Down',
               'Up', 'Down', 'Left', 'Right', '', 'Unknown', 'D-Pad extra')

    def table_fixture(seed=0):
        return [[[(seed + side + bank + i) % 2, 300 + side * 80 + bank * 40 + i]
                 for i in range(20)] for side in range(2) for bank in range(2)]

    cases = []
    for pad, player, assigned, code in itertools.product(range(2), range(2), (-2, -1, 0, 4), range(-1, 226)):
        cases.append((pad, player, assigned, code, 'Macro 1', table_fixture(code)))
    for player, action, own_index, other_index in itertools.product(
            range(2), actions, (-1, 0, 3, 4, 7, 8, 11, 19), (-1, 0, 3, 8, 19)):
        tables = table_fixture(own_index)
        if own_index >= 0: tables[player * 2][own_index][1] = 65
        if other_index >= 0: tables[(1-player) * 2][other_index][1] = 65
        cases.append((0, player, 0, 65, action, tables))
    for player, action, dside, direction in itertools.product(range(2), actions, range(2), range(4)):
        tables = table_fixture(direction)
        target = actions.index(action) if action in actions[:20] else (
            ('Up','Down','Left','Right').index(action) if action in ('Up','Down','Left','Right') else 8)
        tables[dside * 2][direction][1] = tables[player * 2][target][1]
        cases.append((0, player, 0, 65, action, tables))
    for player, action, code, pattern in itertools.product(range(2), actions, range(-1, 43), range(5)):
        tables = table_fixture(pattern)
        for i in range(20):
            if (pattern == 0 or (pattern == 1 and i < 8) or (pattern == 2 and i >= 8)
                    or (pattern == 3 and i % 2 == 0)):
                tables[player * 2 + 1][i][1] = code
        cases.append((1, player, 0, code, action, tables))
    payload = []
    for pad, player, assigned, code, action, tables in cases:
        flat = [v for table in tables for binding in table for v in binding]
        payload.append(' '.join(['t', *map(str, (pad, player, assigned, code)), json.dumps(action),
                                 *map(str, flat)]) + '\n')
    output = subprocess.run([str(args.test.resolve()), '--probe'], input=''.join(payload),
                            text=True, capture_output=True, check=True, timeout=120).stdout.splitlines()
    if len(output) != len(cases): raise RuntimeError('Missing ported results')
    failures = []
    signed = lambda value: value if value < 0x80000000 else value - 0x100000000
    for case, line in zip(cases, output):
        pad, player, assigned, code, action, tables = case
        heap = 0x2100000
        for side in range(2):
            for bank, base in enumerate((0x8420c0, 0x842178)):
                for index, native_slot in enumerate(SLOTS):
                    address = base + side * 0x170 + native_slot * 8
                    flag, value = tables[side * 2 + bank][index]
                    put(address, flag)
                    put(address + 4, value)
        put(0x842000 + player * 4, assigned)
        string = allocate(24)
        encoded = action.encode('ascii')
        uc.mem_write(string, bytes(24))
        put(string + 16, len(encoded))
        put(string + 20, 15 if len(encoded) < 16 else len(encoded))
        data = string if len(encoded) < 16 else allocate(len(encoded) + 1)
        if data != string: put(string, data)
        uc.mem_write(data, encoded + b'\0')
        put(stack, stop)
        put(stack + 4, code)
        uc.reg_write(UC_X86_REG_ESP, stack)
        uc.reg_write(UC_X86_REG_ECX, player)
        uc.reg_write(UC_X86_REG_EDX, string)
        try: uc.emu_start(0x454830 if pad else 0x457bf0, stop, count=1000000)
        except Exception:
            print('Native failure', case, hex(uc.reg_read(UC_X86_REG_EIP)))
            raise
        if uc.reg_read(UC_X86_REG_EIP) != stop: raise RuntimeError('Original mapper did not return')
        result = [signed(uc.reg_read(UC_X86_REG_EAX))]
        for side in range(2):
            for base in (0x8420c0, 0x842178):
                for native_slot in SLOTS:
                    address = base + side * 0x170 + native_slot * 8
                    result.extend((int(uc.mem_read(address, 1)[0] != 0), signed(word(address + 4))))
        ported = list(map(int, line.split()))
        if result != ported: failures.append({'case': case, 'original': result, 'ported': ported})
    report = {'original_sha256': DIGEST, 'test_sha256': hashlib.sha256(args.test.read_bytes()).hexdigest(),
              'cases': len(cases), 'groups': {str(k): sum(c[0] == k for c in cases) for k in (0, 1)},
              'mismatches': len(failures), 'failures': failures}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f'Controls direct mapping: {len(cases)} cases, {len(failures)} mismatches')
    if failures: raise SystemExit(1)


if __name__ == '__main__':
    main()
