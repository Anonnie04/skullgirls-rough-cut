"""Compare native glyph overrides and the complete binding-label refresh chain.

Runs FUN_0051e9f0 and FUN_006874e0 with original string comparisons.
Settings string retrieval, localization and backend detected styles are fixture
boundaries; physical device detection and glyph artwork are not certified.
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

    style, localized = 0, 'Button'
    settings, reads = {}, []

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

    def service(machine, address, size, data):
        sp = uc.reg_read(UC_X86_REG_ESP)
        if address == 0x44ddf0:
            native_return(allocate(word(sp + 4)))
        elif address == 0x55f940:
            key = read_string(word(sp + 4))
            reads.append(key)
            if key in settings:
                set_string(word(sp + 8), settings[key])
            native_return(int(key in settings), 8)
        elif address == 0x5d9340:
            if read_string(word(sp + 8)) != 'Button':
                raise RuntimeError('Unexpected localization request')
            output = word(sp + 4)
            set_string(output, localized)
            native_return(output, 8)
        else:
            native_return()

    for address in (0x44ddf0, 0x6cd2a4, 0x6cd068, 0x531690, 0x6cd795, 0x55f940, 0x5d9340):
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

    run(0x442f10, 0, 0)
    actions = [read_string(0x84d4f0 + i * 24) for i in range(16)]
    cases = []
    tokens = [None, '', 'AutoDetect', 'Unknown', ' Xbox', 'Xbox ', 'Generic controller']
    for token in ('Xbox', 'PlayStation', 'Generic'):
        tokens.extend(''.join(chars) for chars in itertools.product(*[(c.lower(), c.upper()) for c in token]))
    for device, token in itertools.product(range(5), tokens):
        cases.append(('j', 0, device, (-1, 2, 6, 7, 9), token, 0, 'Button'))
    for device, detected, token in itertools.product((0, 1, 2, 3, 4, 5, 6, 0xffffffff), range(-1, 10),
                                                     (None, 'AutoDetect', 'Xbox', 'PlayStation', 'Generic')):
        cases.append(('j', 0, device, (detected,) * 5, token, 0, 'Button'))
    for player, device, token, seed in itertools.product(range(2), (0, 1, 2, 3, 4, 5, 0xffffffff),
            (None, 'AutoDetect', 'Xbox', 'pLaYsTaTiOn', 'Generic', 'Generic '), (0, 8, 22, 96, 219)):
        cases.append(('I', player, device, (0, 1, 6, 7, -1), token, seed, 'Button'))
    for player, device, localized in itertools.product(range(2), range(5), ('', 'AButton', 'DButton', 'ボタン', 'Кнопка')):
        cases.append(('I', player, device, (0, 1, 6, 7, 9), 'Generic', 8, localized))

    def settings_for(device, token):
        result = {'OPT_STR_GLYPH_SET' + str(i): 'Xbox' for i in range(5) if i != device}
        if token is not None:
            result['OPT_STR_GLYPH_SET' + str(device)] = token
        return result

    def tables_for(seed):
        return [[[(side + bank + i) % 2, (seed + side * 7 + i) % (225 if bank == 0 else 42)]
                 for i in range(20)] for side in range(2) for bank in range(2)]

    payload = []
    for kind, player, device, detected, token, seed, localized in cases:
        settings = settings_for(device, token)
        fields = [kind] + ([str(player)] if kind == 'I' else []) + [str(device), *map(str, detected)]
        if kind == 'I':
            fields.append(json.dumps(localized, ensure_ascii=False))
        fields += [str(len(settings))]
        fields += [json.dumps(v, ensure_ascii=False) for pair in settings.items() for v in pair]
        if kind == 'I':
            fields += [str(v) for table in tables_for(seed) for binding in table for v in binding]
        payload.append(' '.join(fields) + '\n')
    output = subprocess.run([str(args.test.resolve()), '--probe'], input=''.join(payload),
                            encoding='utf-8', capture_output=True, check=True, timeout=120).stdout.splitlines()
    if len(output) != len(cases):
        raise RuntimeError('Missing ported label results')
    failures = []
    for case, line in zip(cases, output):
        heap = 0x2100000
        expected = shlex.split(line)
        kind, player, device, detected, token, seed, localized = case
        settings, reads = settings_for(device, token), []
        backend = allocate(0x1200)
        put(0xc5ea50, backend)
        for index, value in enumerate(detected):
            put(backend + 0x1170 + index * 4, value)
        signed = lambda v: v if v < 0x80000000 else v - 0x100000000
        if kind == 'j':
            run(0x51e9f0, 0, 0, (device,))
            actual = [str(signed(uc.reg_read(UC_X86_REG_EAX))), reads[0] if reads else '']
            if len(reads) > 1:
                raise RuntimeError('Unexpected duplicate option reads')
        else:
            tables = tables_for(seed)
            for i, action in enumerate(actions):
                set_string(0x84d4f0 + i * 24, action)
            for side in range(2):
                for bank, base in enumerate((0x8420c0, 0x842178)):
                    for index, native_slot in enumerate(SLOTS):
                        address = base + side * 0x170 + native_slot * 8
                        flag, code = tables[side * 2 + bank][index]
                        put(address, flag)
                        put(address + 4, code)
            glyph_cache = allocate(8)
            put(glyph_cache, -9)
            put(glyph_cache + 4, -9)
            put(0xc601e8, glyph_cache)
            put(0x842000 + player * 4, device)
            pane, rows = allocate(0x6c), allocate(23 * 0xf4)
            uc.mem_write(rows, bytes(23 * 0xf4))
            put(pane, rows)
            choices = []
            for row in range(23):
                choice = allocate(24)
                set_string(choice, 'Off')
                choices.append(choice)
                put(rows + row * 0xf4 + 0xc4, choice)
                put(rows + row * 0xf4 + 0xc8, choice + 24)
                put(rows + row * 0xf4 + 0xcc, choice + 24)
            run(0x6874e0, player, pane)
            actual = [str(signed(word(glyph_cache + player * 4))), str(len(reads)), *reads,
                      *[read_string(choices[row]) for row in range(5, 21)]]
            if any(read_string(choices[row]) != 'Off' for row in (*range(5), 21, 22)):
                raise RuntimeError('Original refresh changed a non-binding row')
            if word(glyph_cache + (1 - player) * 4) != 0xfffffff7:
                raise RuntimeError('Unexpected native glyph cache mutation')
            for side in range(2):
                for bank, base in enumerate((0x8420c0, 0x842178)):
                    for index, native_slot in enumerate(SLOTS):
                        address = base + side * 0x170 + native_slot * 8
                        if [uc.mem_read(address, 1)[0], word(address + 4)] != tables[side * 2 + bank][index]:
                            raise RuntimeError('Label refresh unexpectedly mutated a native binding')
        if actual != expected:
            failures.append({'case': case, 'original': actual, 'ported': expected})
    report = {'original_sha256': DIGEST,
              'test_sha256': hashlib.sha256(args.test.read_bytes()).hexdigest(),
              'cases': len(cases), 'groups': {k: sum(c[0] == k for c in cases) for k in ('j', 'I')},
              'mismatches': len(failures), 'failures': failures}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f'Controls glyph selection: {len(cases)} cases, {len(failures)} mismatches')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
