"""Execute original keyboard/pad assignment and compare ordered settings effects.

FUN_00687a90/FUN_00689c20, keyboard defaults FUN_0052d480, and their
string, keyword, direction and label helpers run
as original x86. Only allocation/free, settings storage, logging and the stack
cookie check are supplied by the harness. FUN_0055f430's option-type filtering
runs natively. This is not a save-file, hardware or screen acceptance test.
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

DIGEST = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"
ACTIONS = ['D-Pad Up', 'D-Pad Down', 'D-Pad Left', 'D-Pad Right',
           'Analog Up', 'Analog Down', 'Analog Left', 'Analog Right',
           'Light Punch', 'Medium Punch', 'Hard Punch', 'Light Kick', 'Medium Kick', 'Hard Kick',
           'Start Button', 'Select Button', 'Macro 1', 'Macro 2', 'Right Analog Up', 'Right Analog Down']
KEYS = ['OPT_STR_' + key for key in ['DPAD_UP', 'DPAD_DOWN', 'DPAD_LEFT', 'DPAD_RIGHT',
        'ANALOG_UP', 'ANALOG_DOWN', 'ANALOG_LEFT', 'ANALOG_RIGHT', 'LP', 'MP', 'HP',
        'LK', 'MK', 'HK', 'START', 'SELECT', 'SHORTCUT1', 'SHORTCUT2']] + ['', '']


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
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX,
                                  UC_X86_REG_ESP, UC_X86_REG_EIP)
    raw = args.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        parser.error('Original executable differs from pinned build')
    pe = pefile.PE(data=raw)
    uc = Uc(UC_ARCH_X86, UC_MODE_32)
    image = pe.OPTIONAL_HEADER
    uc.mem_map(image.ImageBase, (image.SizeOfImage + 4095) & ~4095)
    uc.mem_write(image.ImageBase, pe.get_memory_mapped_image())
    uc.mem_map(0, 4096)  # SEH
    uc.mem_map(0x2000000, 0x200000)
    stop, stack, heap = 0x2000000, 0x20f0000, 0x2100000
    read_word = lambda a: struct.unpack('<I', uc.mem_read(a, 4))[0]
    write_word = lambda a, v: uc.mem_write(a, struct.pack('<I', v & 0xffffffff))

    def allocate(size):
        nonlocal heap
        address = heap
        heap += (size + 31) & ~31
        if heap >= 0x2200000:
            raise RuntimeError('Native allocation fixture exhausted')
        return address

    def read_string(address):
        length = read_word(address + 16)
        data = read_word(address) if read_word(address + 20) > 15 else address
        if length > 10000:
            raise RuntimeError('Malformed original string in harness')
        return bytes(uc.mem_read(data, length)).decode('latin1')

    def write_string(address, value):
        data = value.encode('latin1')
        uc.mem_write(address, bytes(24))
        write_word(address + 16, len(data))
        write_word(address + 20, 15 if len(data) < 16 else len(data))
        target = address if len(data) < 16 else allocate(len(data) + 1)
        if target != address:
            write_word(address, target)
        uc.mem_write(target, data + b'\0')

    def native_return(value=None, popped=0):
        sp = uc.reg_read(UC_X86_REG_ESP)
        target = read_word(sp)
        uc.reg_write(UC_X86_REG_ESP, sp + 4 + popped)
        if value is not None:
            uc.reg_write(UC_X86_REG_EAX, value)
        uc.reg_write(UC_X86_REG_EIP, target)

    settings, reads, writes = {}, [], []

    def service(machine, address, size, data):
        sp = uc.reg_read(UC_X86_REG_ESP)
        if address == 0x44ddf0:
            native_return(allocate(read_word(sp + 4)))
        elif address in (0x6cd2a4, 0x6cd068, 0x4b7980):
            native_return()
        elif address == 0x55f850:
            key = read_string(read_word(sp + 4))
            reads.append(key)
            write_string(read_word(sp + 8), settings.get(key, ''))
            native_return(int(key in settings), 8)
        elif address == 0x55f680:
            key, value = read_string(read_word(sp + 4)), read_string(read_word(sp + 8))
            writes.append([key, value])
            settings[key] = value
            native_return(popped=8)

    for address in (0x44ddf0, 0x6cd2a4, 0x6cd068, 0x4b7980, 0x55f850, 0x55f680):
        uc.hook_add(UC_HOOK_CODE, service, begin=address, end=address)

    # Original static initialization of the keyboard suffix. Stop before its
    # atexit registration, whose process-lifetime cleanup is outside this test.
    uc.reg_write(UC_X86_REG_ESP, stack)
    uc.emu_start(0x421700, 0x42171b, count=20)
    if uc.reg_read(UC_X86_REG_EIP) != 0x42171b or read_string(0x845320) != 'KEY':
        raise RuntimeError('Original keyboard suffix initialization failed')

    cases = []
    fixture = lambda slot: {key + 'KEY' + str(slot): 'old:' + key for key in KEYS}
    for action, code in itertools.product(ACTIONS, range(225)):
        cases.append((0, 0, code, action, fixture(0)))
    # Every target/collision pairing, including the duplicate empty keyword,
    # independent player/mapped-keyboard suffixes and paired direction aliases.
    for (player, slot), action, collision in itertools.product(
            ((0, 0), (1, 1), (1, 3)), ACTIONS, range(20)):
        values = fixture(slot)
        values[KEYS[collision] + 'KEY' + str(slot)] = 'S Key'
        cases.append((player, slot, 83, action, values))
    for action, code in itertools.product(ACTIONS + ['Unknown action'], (0, 1, 13, 38, 65, 83, 191, 223, 224)):
        cases.append((1, 3, code, action, {}))
    for action in ACTIONS:
        values = {key + 'KEY3': 'S Key' for key in KEYS}
        cases.append((1, 3, 83, action, values))
    # A long prior binding exercises native heap-backed temporary strings.
    for action in ACTIONS:
        values = {key + 'KEY0': 'old binding with more than fifteen characters' for key in KEYS}
        values['OPT_STR_MKKEY0'] = 'A Key'
        cases.append((0, 0, 65, action, values))

    # Retain the keyboard suite and add gamepad cases with native slot values.
    cases = [('b', *case) for case in cases]
    for player, action, code in itertools.product(range(2), ACTIONS, range(42)):
        values = {key + 'PAD' + str(player): 'old:' + key for key in KEYS}
        cases.append(('g', player, player, code, action, values))
    for action, collision, (code, label), old in itertools.product(
            ACTIONS, range(20), ((0, 'DUp'), (25, 'AUp'), (12, 'Button 1')),
            ('ADown', 'DLeft')):
        values = {key + 'PAD1': old for key in KEYS}
        values[KEYS[collision] + 'PAD1'] = label
        cases.append(('g', 1, 1, code, action, values))
    for action, code in itertools.product(ACTIONS + ['Unknown action'], (0, 6, 10, 12, 28, 29, 40, 41)):
        cases.append(('g', 0, 0, code, action, {}))
    for action in ACTIONS:
        values = {key + 'PAD0': 'Button 1' for key in KEYS}
        cases.append(('g', 0, 0, 12, action, values))
    for player, populated in itertools.product((-1, 0, 1, 3), (False, True)):
        values = fixture(player) if populated else {}
        cases.append(('r', player, player, 0, '', values))

    def quote(value):
        return json.dumps(value, ensure_ascii=False)

    payload = ''.join(' '.join([kind, str(player), str(slot), str(code), quote(action), str(len(values)),
                      *(quote(s) for pair in values.items() for s in pair)]) + '\n'
                      for kind, player, slot, code, action, values in cases)
    output = subprocess.run([str(args.test.resolve()), '--probe'], input=payload,
                            text=True, capture_output=True, check=True, timeout=60).stdout.splitlines()
    if len(output) != len(cases):
        raise RuntimeError('Missing assignment probe results')
    failures = []
    for case, line in zip(cases, output):
        kind, player, slot, code, action, initial = case
        fields = shlex.split(line)
        accepted, count = int(fields[0]), int(fields[1])
        expected_reads = fields[2:2 + count]
        offset = count + 2
        write_count = int(fields[offset])
        expected_writes = [fields[i:i + 2] for i in range(offset + 1, len(fields), 2)]
        if len(expected_writes) != write_count or any(len(pair) != 2 for pair in expected_writes):
            raise RuntimeError('Malformed ported writes')
        settings, reads, writes = dict(initial), [], []
        heap = 0x2100000
        write_string(stop + 0x100, action)
        write_word(stack, stop)
        write_word(stack + 4, stop + 0x100)
        write_word(0x842628 + player * 4, slot)
        uc.reg_write(UC_X86_REG_ESP, stack)
        uc.reg_write(UC_X86_REG_ECX, player)
        uc.reg_write(UC_X86_REG_EDX, code)
        uc.emu_start({'b': 0x687a90, 'g': 0x689c20, 'r': 0x52d480}[kind], stop, count=1000000)
        if uc.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError('Original assignment did not return')
        # Restore is void: only completion and ordered storage effects count.
        original = [1 if kind == 'r' else uc.reg_read(UC_X86_REG_EAX) & 255, reads, writes]
        ported = [accepted, expected_reads, expected_writes]
        if original != ported:
            failures.append({'case': case, 'original': original, 'ported': ported})
    report = {'original_sha256': DIGEST,
              'test_sha256': hashlib.sha256(args.test.read_bytes()).hexdigest(),
              'cases': len(cases),
              'groups': {name: sum(case[0] == kind for case in cases)
                         for kind, name in (('b', 'keyboard'), ('g', 'pad'), ('r', 'keyboard_defaults'))},
              'mismatches': len(failures), 'failures': failures}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f"Controls assignment: {len(cases)} cases, {len(failures)} mismatches")
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
