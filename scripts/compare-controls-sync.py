"""Compare original table publication, reload, and complete defaults sync.

Executes FUN_0052a520, FUN_00527d50, their name parsers, and (for reset cases)
the complete FUN_00526220 call chain. Only allocation/free, settings storage,
logging and stack-cookie checks are supplied. No synchronization calls are
stubbed. This does not test OS input adapters, disk saves or UI presentation.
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
SLOTS = (0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 9, 11, 13, 14, 15, 16, 17, 18, 19)
KEYS = ['OPT_STR_' + key for key in ('DPAD_UP', 'DPAD_DOWN', 'DPAD_LEFT', 'DPAD_RIGHT',
        'ANALOG_UP', 'ANALOG_DOWN', 'ANALOG_LEFT', 'ANALOG_RIGHT', 'LP', 'MP', 'HP',
        'LK', 'MK', 'HK', 'START', 'SELECT', 'SHORTCUT1', 'SHORTCUT2', 'RIGHT_ANALOG_UP', 'RIGHT_ANALOG_DOWN')]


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

    def set_string(address, value):
        data = value.encode('latin1')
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

    settings, records, reads, writes, calls, pending = {}, {}, [], [], [], None

    def flush():
        nonlocal pending
        if pending is None:
            return
        key, record = pending
        value = bytes(uc.mem_read(record + 8, 64)).split(b'\0')[0].decode('latin1')
        writes.append([key, value, word(record), uc.mem_read(record + 4, 1)[0]])
        settings[key] = value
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
        elif address == 0x55f850:
            flush()
            key = string(word(sp + 4))
            reads.append(key)
            # Preserve the native missing-key contract: leave output untouched.
            if key in settings:
                set_string(word(sp + 8), settings[key])
            native_return(int(key in settings), 8)
        elif address in (0x52a520, 0x527d50):
            flush()
            calls.append((10 if address == 0x52a520 else 20) + uc.reg_read(UC_X86_REG_ECX))
            # Observe, then execute the original synchronization function.

    for address in (0x44ddf0, 0x6cd2a4, 0x6cd068, 0x4b7980, 0x55fca0, 0x55f850, 0x52a520, 0x527d50):
        uc.hook_add(UC_HOOK_CODE, service, begin=address, end=address)
    for start, end, address, suffix in ((0x4216d0, 0x4216eb, 0x845298, 'PAD'),
                                      (0x421700, 0x42171b, 0x845320, 'KEY')):
        uc.reg_write(UC_X86_REG_ESP, stack)
        uc.emu_start(start, end, count=20)
        if uc.reg_read(UC_X86_REG_EIP) != end or string(address) != suffix:
            raise RuntimeError('Original suffix initialization failed')

    labels = [c + ' Key' for c in '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ']
    labels += [str(i) + ' NumPad Key' for i in range(10)]
    labels += [s + ' Key' for s in ('INVALID', 'UNMAPPED', 'Return', 'Caps Lock', 'Space', 'Page Up',
        'Page Down', 'End', 'Home', 'Left Arrow', 'Up Arrow', 'Right Arrow', 'Down Arrow', 'Insert', 'Delete',
        'Multiply', 'Add', 'Subtract', 'Divide', 'LShift', 'RShift', 'LCtrl', 'RCtrl', 'Semicolon', 'Comma',
        'Period', 'Forward Slash', 'Left Brace', 'Back Slash', 'Right Brace', 'Quote')]
    labels += ['Button ' + str(i) for i in range(1, 21)]
    labels += ['INVALID Button', 'UNMAPPED Button', 'DUp', 'DDown', 'DLeft', 'DRight', 'AUp', 'ADown',
               'ALeft', 'ARight', 'RAUp', 'RADown']
    labels += ['{' + s + '}' for s in ('btn1', 'btn2', 'btn3', 'btn4', 'l1', 'l2', 'r1', 'r2',
        'dpad_up', 'dpad_down', 'dpad_left', 'dpad_right', 'analog_up', 'analog_down', 'analog_left',
        'analog_right', 'select', 'start')]
    labels += ['', 'bad', 'a Key', 'A Key ', ' A Key', 'button 1', '{BTN1}', '{btn1}x', 'Button 21',
               'Button 01', 'Escape Key', '0', '41', 'A' * 80]
    cases = [('P', player, 0, seed, {}) for player, seed in itertools.product(range(2), range(225))]
    for player, text in itertools.product(range(2), labels):
        values = {key + suffix + str(player): text for key, suffix in itertools.product(KEYS, ('KEY', 'PAD'))}
        cases.append(('L', player, 0, 0, values))
    for player, key, suffix, text in itertools.product(range(2), KEYS, ('KEY', 'PAD'),
            ('A Key', 'UNMAPPED Key', 'Button 1', '{start}', '', 'bad', 'B Key ')):
        cases.append(('L', player, 0, 0, {key + suffix + str(player): text}))
    for player in range(2):
        cases.append(('L', player, 0, 0, {}))
    for player, slot, seed in itertools.product(range(2), range(2), list(range(50)) + [65, 83, 90, 223, 224]):
        cases.append(('S', player, slot, seed, {}))

    def request(case):
        kind, player, slot, seed, values = case
        if kind == 'P':
            return f'P {player} {seed}\n'
        if kind == 'S':
            return f'S {player} {slot} {seed}\n'
        return ' '.join(['L', str(player), str(len(values)),
                         *(json.dumps(s) for pair in values.items() for s in pair)]) + '\n'

    output = subprocess.run([str(args.test.resolve()), '--probe'], input=''.join(map(request, cases)),
                            text=True, capture_output=True, check=True, timeout=120).stdout.splitlines()
    if len(output) != len(cases):
        raise RuntimeError('Missing ported synchronization results')
    failures = []
    for case, line in zip(cases, output):
        kind, player, slot, seed, initial = case
        fields = shlex.split(line)
        read_count = int(fields[0])
        expected_reads = fields[1:read_count + 1]
        pos = read_count + 1
        write_count = int(fields[pos])
        pos += 1
        expected_writes = [fields[i:i + 2] + [0, 1] for i in range(pos, pos + write_count * 2, 2)]
        remaining = list(map(int, fields[pos + write_count * 2:]))
        if len(remaining) != (164 if kind == 'S' else 161):
            raise RuntimeError('Malformed table/sync result')
        heap, settings, records, reads, writes, calls, pending = 0x2100000, dict(initial), {}, [], [], [], None
        for bank, base in enumerate((0x8420c0, 0x842178)):
            for side in range(2):
                for index, native_slot in enumerate(SLOTS):
                    address = base + side * 0x170 + native_slot * 8
                    put(address, (index + side) % 2)
                    put(address + 4, (seed + side * 7 + index) % (225 if bank == 0 else 42))
        put(0x842628 + player * 4, slot)
        put(stack, stop)
        uc.reg_write(UC_X86_REG_ESP, stack)
        uc.reg_write(UC_X86_REG_ECX, player)
        uc.emu_start({'P': 0x52a520, 'L': 0x527d50, 'S': 0x526220}[kind], stop, count=2000000)
        if uc.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError('Original synchronization did not return')
        flush()
        tables = []
        for base in (0x8420c0, 0x842178):
            for side in range(2):
                for native_slot in SLOTS:
                    address = base + side * 0x170 + native_slot * 8
                    tables.extend((int(uc.mem_read(address, 1)[0] != 0), word(address + 4)))
        if reads != expected_reads or writes != expected_writes or tables + calls != remaining:
            failures.append({'case': case, 'original': [reads, writes, tables, calls],
                             'ported': [expected_reads, expected_writes, remaining[:160], remaining[160:]]})
    report = {'original_sha256': DIGEST,
              'test_sha256': hashlib.sha256(args.test.read_bytes()).hexdigest(),
              'cases': len(cases), 'groups': {kind: sum(c[0] == kind for c in cases) for kind in ('P', 'L', 'S')},
              'mismatches': len(failures), 'failures': failures}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f"Controls synchronization: {len(cases)} cases, {len(failures)} mismatches")
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
