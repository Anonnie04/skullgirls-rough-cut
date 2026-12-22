"""Compare original option choice lookup FUN_0066c350 and keyword routing.

Native membership, key construction and choice comparison execute unchanged.
The typed settings getter is supplied as a returned-string/missing boundary.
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
            source = uc.reg_read(UC_X86_REG_ECX)
            if source not in (game + 0x2aec, game + 0x2afc):
                raise RuntimeError(f'Unexpected settings store {source:x}')
            alternate = source == game + 0x2afc
            reads.append((alternate, key))
            values = alternate_settings if alternate else settings
            if key in values:
                set_string(word(sp + 8), values[key])
            native_return(int(key in values), 8)
        else:
            native_return()

    for address in (0x44ddf0, 0x6cd2a4, 0x6cd068, 0x531690, 0x6cd795, 0x55f940):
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

    keywords = ['OPT_STR_' + x for x in ('LP', 'MP', 'HP', 'LK', 'MK', 'HK', 'UP', 'DOWN',
        'LEFT', 'RIGHT', 'START', 'SELECT', 'CNTRLR_SELECTION', 'GLYPH_SET', 'SHORTCUT1',
        'SHORTCUT2', 'RIGHTSTICKASSIST', 'MACRO1', 'MACRO2', 'RIGHT_ANALOG_UP', 'RIGHT_ANALOG_DOWN',
        'VOLUME', 'LP0', 'LPPAD')]
    keywords += ['', 'ACT_CONFIGALL', 'opt_str_lp', 'OPT_STR_LP ', 'OPT_STR_L', 'OPT_STR_',
                 'A' * 80, '繝懊ち繝ｳ']
    scenarios = [([], None, None), (['', 'Off', 'On'], '', 'On'),
                 (['Off', 'On', 'On'], 'On', 'Off'), (['Off', 'On'], None, 'On'),
                 (['Off', 'On'], 'Off', None), (['on', 'On '], 'On', 'off'),
                 (['Button ' * 12, '繝懊ち繝ｳ', 'ﾐ墟ｽﾐｾﾐｿﾐｺﾐｰ'], '繝懊ち繝ｳ', 'Button ' * 12),
                 (['Xbox', 'Generic', 'AutoDetect'], 'Unknown', 'Generic'),
                 (['x' * 200, 'x' * 200], 'x' * 200, 'y' * 200)]
    cases = list(itertools.product(keywords, (False, True), (False, True),
                 (-2147483648, -1, 0, 1, 4, 2147483647), range(len(scenarios))))

    def values_for(keyword, player, value):
        if value is None:
            return {}
        return {keyword + pad + suffix: value for pad in ('', 'PAD') for suffix in ('', str(player))}

    payload = []
    for keyword, pad, alternate, player, scenario in cases:
        choices, primary, secondary = scenarios[scenario]
        fields = ['f', json.dumps(keyword, ensure_ascii=False), str(int(pad)), str(int(alternate)),
                  str(player), str(len(choices)), *[json.dumps(v, ensure_ascii=False) for v in choices]]
        for value in (primary, secondary):
            values = values_for(keyword, player, value)
            fields += [str(len(values)), *[json.dumps(v, ensure_ascii=False) for pair in values.items() for v in pair]]
        payload.append(' '.join(fields) + '\n')
    output = subprocess.run([str(args.test.resolve()), '--probe'], input=''.join(payload),
                            encoding='utf-8', capture_output=True, check=True, timeout=120).stdout.splitlines()
    if len(output) != len(cases):
        raise RuntimeError('Missing ported choice results')
    failures = []
    for case, line in zip(cases, output):
        heap = 0x2100000
        keyword, pad, alternate, player, scenario = case
        choices, primary, secondary = scenarios[scenario]
        settings = values_for(keyword, player, primary)
        alternate_settings = values_for(keyword, player, secondary)
        reads = []
        row = allocate(0xf4)
        uc.mem_write(row, bytes(0xf4))
        set_string(row + 0xac, keyword)
        vector = allocate(max(24, len(choices) * 24))
        for index, value in enumerate(choices):
            set_string(vector + index * 24, value)
        put(row + 0xc4, vector)
        put(row + 0xc8, vector + len(choices) * 24)
        put(row + 0xcc, vector + len(choices) * 24)
        uc.mem_write(row + 0xe6, bytes((alternate, pad)))
        before = bytes(uc.mem_read(row, 0xf4))
        run(0x66c350, game, row, (player,))
        if len(reads) != 1:
            raise RuntimeError('Unexpected number of settings reads')
        result = uc.reg_read(UC_X86_REG_EAX)
        if result >= 0x80000000:
            result -= 0x100000000
        actual = [str(result), str(int(reads[0][0])), reads[0][1]]
        if before != bytes(uc.mem_read(row, 0xf4)) or choices != [read_string(vector + i * 24) for i in range(len(choices))]:
            raise RuntimeError('Native choice lookup mutated the row')
        expected = shlex.split(line)
        if actual != expected:
            failures.append({'case': case, 'original': actual, 'ported': expected})
    refresh_cases = list(itertools.product(range(2), (False, True), range(9), (False, True)))

    def refresh_fixture(player, seed, empty):
        rows, primary_values, alternate_values = [], {}, {}
        if empty:
            return rows, primary_values, alternate_values
        for index, keyword in enumerate(keywords):
            choices, primary, secondary = scenarios[(seed + index) % len(scenarios)]
            rows.append(((index + seed) % 7, keyword, (index + seed) % 2,
                         ((index + seed) // 2) % 2, (index % 5) - 1, choices))
            primary_values.update(values_for(keyword, player, primary))
            alternate_values.update(values_for(keyword, player, secondary))
        return rows, primary_values, alternate_values

    payload = []
    for player, disabled, seed, empty in refresh_cases:
        rows, primary_values, alternate_values = refresh_fixture(player, seed, empty)
        fields = ['F', str(player), str(int(disabled)), str(len(rows))]
        for row_type, keyword, pad, alternate, selected, choices in rows:
            fields += [str(row_type), json.dumps(keyword, ensure_ascii=False), str(pad), str(alternate),
                       str(selected), str(len(choices)), *[json.dumps(v, ensure_ascii=False) for v in choices]]
        for values in (primary_values, alternate_values):
            fields += [str(len(values)), *[json.dumps(v, ensure_ascii=False) for pair in values.items() for v in pair]]
        payload.append(' '.join(fields) + '\n')
    output = subprocess.run([str(args.test.resolve()), '--probe'], input=''.join(payload),
                            encoding='utf-8', capture_output=True, check=True, timeout=120).stdout.splitlines()
    if len(output) != len(refresh_cases):
        raise RuntimeError('Missing ported refresh results')
    for case, line in zip(refresh_cases, output):
        heap = 0x2100000
        player, disabled, seed, empty = case
        rows, settings, alternate_settings = refresh_fixture(player, seed, empty)
        reads = []
        handler, panes, row_base = allocate(0x200), allocate(0xd8), allocate(max(0xf4, len(rows) * 0xf4))
        uc.mem_write(handler, bytes(0x200))
        uc.mem_write(panes, bytes(0xd8))
        uc.mem_write(row_base, bytes(max(0xf4, len(rows) * 0xf4)))
        put(handler + 0x1c, game)
        put(handler + 0x60, panes)
        pane = panes + player * 0x6c
        put(pane, row_base)
        put(pane + 4, row_base + len(rows) * 0xf4)
        # Zero visible rows: original selection pass runs, presentation loop exits.
        put(pane + 0xc, 0)
        uc.mem_write(pane + 0x45, bytes((disabled,)))
        snapshots = []
        vectors = []
        for index, (row_type, keyword, pad, alternate, selected, choices) in enumerate(rows):
            row = row_base + index * 0xf4
            put(row, row_type)
            set_string(row + 0xac, keyword)
            vector = allocate(max(24, len(choices) * 24))
            for j, value in enumerate(choices):
                set_string(vector + j * 24, value)
            put(row + 0xc4, vector)
            put(row + 0xc8, vector + len(choices) * 24)
            put(row + 0xcc, vector + len(choices) * 24)
            put(row + 0xdc, selected)
            uc.mem_write(row + 0xe6, bytes((alternate, pad)))
            snapshots.append(bytes(uc.mem_read(row, 0xf4)))
            vectors.append(vector)
        pane_before, handler_before = bytes(uc.mem_read(panes, 0xd8)), bytes(uc.mem_read(handler, 0x200))
        run(0x6740e0, handler, 0, (player,))
        selected = []
        for index, row_data in enumerate(rows):
            row = row_base + index * 0xf4
            value = word(row + 0xdc)
            selected.append(str(value if value < 0x80000000 else value - 0x100000000))
            after = bytes(uc.mem_read(row, 0xf4))
            if after[:0xdc] + after[0xe0:] != snapshots[index][:0xdc] + snapshots[index][0xe0:]:
                raise RuntimeError('Native refresh changed non-selection row fields')
            if row_data[-1] != [read_string(vectors[index] + j * 24) for j in range(len(row_data[-1]))]:
                raise RuntimeError('Native refresh changed choices')
        if pane_before != bytes(uc.mem_read(panes, 0xd8)) or handler_before != bytes(uc.mem_read(handler, 0x200)):
            raise RuntimeError('Native selection pass changed handler/panes')
        actual = [str(len(rows)), *selected, str(len(reads)),
                  *[v for alternate, key in reads for v in (str(int(alternate)), key)]]
        expected = shlex.split(line)
        if actual != expected:
            failures.append({'refresh_case': case, 'original': actual, 'ported': expected})
    report = {'original_sha256': DIGEST,
              'test_sha256': hashlib.sha256(args.test.read_bytes()).hexdigest(),
              'cases': len(cases) + len(refresh_cases),
              'groups': {'lookup': len(cases), 'refresh': len(refresh_cases)}, 'mismatches': len(failures), 'failures': failures}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f'Controls choices: {len(cases) + len(refresh_cases)} cases, {len(failures)} mismatches')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
