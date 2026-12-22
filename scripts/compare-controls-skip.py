"""Execute the pinned original optional-binding skip functor and compare tables.

Runs FUN_006865f0, direction aliases, string comparisons and native binding
lookup unmodified. Only allocation/free and stack-cookie services are supplied.
No UI, input device, settings store or disk save is exercised.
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

    for address in (0x44ddf0, 0x6cd2a4, 0x6cd068):
        uc.hook_add(UC_HOOK_CODE, service, begin=address, end=address)

    actions = ('Macro 1', 'Macro 2', 'Right Analog Up', 'Right Analog Down',
               'Start Button', 'LP', 'DPad Up', '', 'macro 1', 'Macro 1 ', 'Right Analog Down extra')
    cases = []
    # Exhaust pad-code pairs, including the capture/invalid/unmapped sentinels.
    for player, slot, action, incoming, configured in itertools.product(range(2), range(2), actions, range(42), range(42)):
        cases.append((player, slot, incoming, 224, configured, 13, (incoming + configured) % 2, action))
    # Every keyboard code, both match and miss, with pad priority and mapped slots.
    for player, slot, action, key, pad_match, key_match in itertools.product(range(2), range(2), actions, range(225), range(2), range(2)):
        cases.append((player, slot, 4 if pad_match else 41, key, 4, key if key_match else (key + 1) % 225, key % 2, action))
    requests = ['s ' + ' '.join(map(str, c[:7])) + ' ' + json.dumps(c[7]) + '\n' for c in cases]
    output = subprocess.run([str(args.test.resolve()), '--probe'], input=''.join(requests),
                            text=True, capture_output=True, check=True, timeout=120).stdout.splitlines()
    if len(output) != len(cases):
        raise RuntimeError('Missing ported skip results')
    failures = []
    for case, line in zip(cases, output):
        player, slot, incoming, key, configured, key_start, seed, action = case
        heap = 0x2100000
        for side in range(2):
            for bank, base in enumerate((0x8420c0, 0x842178)):
                for index, native_slot in enumerate(SLOTS):
                    address = base + side * 0x170 + native_slot * 8
                    put(address, (seed + side + index + bank) % 2)
                    put(address + 4, (100 if bank == 0 else 200) + side * 20 + index)
        put(0x842178 + player * 0x170 + 14 * 8 + 4, configured)
        put(0x8420c0 + slot * 0x170 + 14 * 8 + 4, key_start)
        put(0x842628 + player * 4, slot)
        string = allocate(24)
        encoded = action.encode('ascii')
        uc.mem_write(string, bytes(24))
        put(string + 16, len(encoded))
        put(string + 20, 15 if len(encoded) < 16 else len(encoded))
        data = string if len(encoded) < 16 else allocate(len(encoded) + 1)
        if data != string:
            put(string, data)
        uc.mem_write(data, encoded + b'\0')
        put(stack, stop)
        put(stack + 4, key)
        put(stack + 8, string)
        uc.reg_write(UC_X86_REG_ESP, stack)
        uc.reg_write(UC_X86_REG_ECX, player)
        uc.reg_write(UC_X86_REG_EDX, incoming)
        uc.emu_start(0x6865f0, stop, count=100000)
        if uc.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError('Original skip did not return')
        result = [uc.reg_read(UC_X86_REG_EAX) & 255]
        for side in range(2):
            for base in (0x8420c0, 0x842178):
                for native_slot in SLOTS:
                    address = base + side * 0x170 + native_slot * 8
                    result.extend((int(uc.mem_read(address, 1)[0] != 0), word(address + 4)))
        ported = list(map(int, line.split()))
        if result != ported:
            failures.append({'case': case, 'original': result, 'ported': ported})
    report = {'original_sha256': DIGEST,
              'test_sha256': hashlib.sha256(args.test.read_bytes()).hexdigest(),
              'cases': len(cases), 'mismatches': len(failures), 'failures': failures}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f'Controls optional skip: {len(cases)} cases, {len(failures)} mismatches')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
