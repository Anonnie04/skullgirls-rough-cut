"""Compare Controls Glyph Set/Right Stick Assist changes in FUN_00678090.
Scene/audio/storage are supplied service boundaries; narration is disabled.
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
        (alternate_settings if alternate else settings)[key] = cstring(record + 8)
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
                    0x6b2580, 0x6b19f0, 0x6ae360, 0x6aa9f0, 0x5d4900, 0x5ba330, 0x5bae70):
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

    cases = [(o, p, k, v, f, s, r, 0) for o, p, k, v, f, s, r in itertools.product(
        range(2), range(2), (0, 2), (False, True), range(16), (0, 1), (0, 1, 2, 3, 4, 0xffffffff))]
    cases += [(o, p, 0, True, 15, s, r, v) for o, p, s, r, v in itertools.product(
        range(2), range(2), (-1, 0, 3), (0, 1, 2, 0xffffffff), (1, 2, 3))]

    def choices_for(option, variant):
        if variant == 1: return []
        if variant == 2: return ['Only']
        if variant == 3: return ['ボタン', 'A' * 80, 'Кнопка']
        return ['AutoDetect', 'Xbox', 'PlayStation', 'Generic'] if option == 0 else ['Off', 'On']

    payload = []
    for option, player, input_kind, visible, flags, selected, requested, variant in cases:
        values = choices_for(option, variant)
        fields = ['o', option, player, input_kind, int(visible), int(bool(flags & 4)),
            int(bool(flags & 8)), int(bool(flags & 8)), int(bool(flags & 8)),
            flags & 1, (flags >> 1) & 1, selected, requested, len(values)]
        payload.append(' '.join(map(str, fields)) + ' ' + ' '.join(json.dumps(v, ensure_ascii=False) for v in values) + '\n')
    output = subprocess.run([str(args.test.resolve()), '--probe'], input=''.join(payload),
                            encoding='utf-8', capture_output=True, check=True, timeout=120).stdout.splitlines()
    if len(output) != len(cases): raise RuntimeError('Missing ported results')
    failures = []
    for case, line in zip(cases, output):
        heap, settings, alternate_settings, events, pending, sound = 0x2100000, {}, {}, [], None, ''
        option, player, input_kind, visible, flags, selected, requested, variant = case
        choices = choices_for(option, variant)
        keyword = 'OPT_STR_GLYPH_SET' if option == 0 else 'OPT_STR_RIGHTSTICKASSIST'
        handler, panes, row = allocate(0x200), allocate(0xd8), allocate(0xf4)
        vector, instances = allocate(max(24, len(choices)*24)), allocate(8)
        uc.mem_write(handler, bytes(0x200))
        uc.mem_write(panes, bytes(0xd8))
        uc.mem_write(row, bytes(0xf4))
        uc.mem_write(instances, bytes(8))
        put(handler + 0x1c, game)
        put(handler + 0x40, 15)
        put(handler + 0x60, panes)
        put(handler + 0xf8 + player * 4, input_kind)
        uc.mem_write(handler + 0xdc, bytes((int(bool(flags & 8)),) * 2))
        pane = panes + player * 0x6c
        put(pane, row)
        put(pane + 4, row + 0xf4)
        put(pane + 0x10, instances)
        put(pane + 0x14, instances + (8 if visible else 0))
        uc.mem_write(pane + 0x47, bytes((int(bool(flags & 8)),)))
        put(row, 1)
        set_string(row + 0x7c, '')
        set_string(row + 0xac, keyword)
        for index, value in enumerate(choices): set_string(vector + index * 24, value)
        put(row + 0xc4, vector)
        put(row + 0xc8, vector + len(choices) * 24)
        put(row + 0xcc, vector + len(choices) * 24)
        put(row + 0xdc, selected)
        uc.mem_write(row + 0xe4, bytes((int(bool(flags & 4)), 0, (flags >> 1) & 1, flags & 1)))
        uc.mem_write(0xc5ea4b, b'\0')
        before_handler = bytes(uc.mem_read(handler, 0x200))
        before_panes = bytes(uc.mem_read(panes, 0xd8))
        before_row = bytes(uc.mem_read(row, 0xf4))
        run(0x678090, handler, 0, (row, 0, player, requested))
        flush()
        after_handler = bytes(uc.mem_read(handler, 0x200))
        after_panes = bytes(uc.mem_read(panes, 0xd8))
        after_row = bytes(uc.mem_read(row, 0xf4))
        offset = player * 0x6c + 0x47
        if (before_handler[:0xdc] + before_handler[0xde:] != after_handler[:0xdc] + after_handler[0xde:]
            or before_panes[:offset] + before_panes[offset+1:] != after_panes[:offset] + after_panes[offset+1:]
            or before_row[:0xdc] + before_row[0xe0:] != after_row[:0xdc] + after_row[0xe0:]
            or choices != [read_string(vector + i*24) for i in range(len(choices))]):
            raise RuntimeError('Unexpected native mutation outside selected index/dirty flags')
        value = word(row + 0xdc)
        actual = [str(value if value < 0x80000000 else value - 0x100000000),
            str(uc.mem_read(handler + 0xdc, 1)[0]), str(uc.mem_read(handler + 0xdd, 1)[0]),
            str(uc.mem_read(pane + 0x47, 1)[0]), str(len(events)), *[v for pair in events for v in pair]]
        for values in (settings, alternate_settings):
            actual += [str(len(values)), *[v for pair in sorted(values.items()) for v in pair]]
        expected = shlex.split(line)
        if actual != expected: failures.append({'case': case, 'original': actual, 'ported': expected})
    report = {'original_sha256': DIGEST, 'test_sha256': hashlib.sha256(args.test.read_bytes()).hexdigest(),
              'cases': len(cases), 'mismatches': len(failures), 'failures': failures}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f'Controls option changes: {len(cases)} cases, {len(failures)} mismatches')
    if failures: raise SystemExit(1)


if __name__ == '__main__':
    main()
