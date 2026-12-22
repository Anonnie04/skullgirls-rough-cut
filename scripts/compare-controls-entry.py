"""Compare Controls capture prompt entry through full FUN_00684a50.

Runs original prompt/action selection, history, skip, capture and publication.
Supplies scene animation, text application, refresh and stable glyph services;
observes title strings/colors, layout position and background visibility.
Does not certify physical rendering, input packet construction or persistence.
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
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EBP, UC_X86_REG_ESP, UC_X86_REG_EIP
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

    mapped, owned, widget, widget_data = -1, 0, 0, 0
    skipped, accepted, animations, refreshes = 0, 0, [], []
    titles, colors, positions = [], [], []

    def service(machine, address, size, data):
        nonlocal pending, mapped, owned, skipped, accepted
        sp = uc.reg_read(UC_X86_REG_ESP)
        if address == 0x44ddf0:
            native_return(allocate(word(sp + 4)))
        elif address in (0x6cd2a4, 0x6cd068, 0x4b7980, 0x531690, 0x5d3610, 0x6cd795):
            native_return()
        elif address in (0x6857d7, 0x6863b6):
            skipped = uc.reg_read(UC_X86_REG_EAX) & 255
        elif address in (0x685802, 0x6863e1):
            accepted = uc.reg_read(UC_X86_REG_EAX) & 255
        elif address == 0x6aa9f0:
            titles.append(bytes(uc.mem_read(word(sp + 4), 128)).split(b'\0')[0].decode('ascii'))
            native_return(1, 4)
        elif address == 0x6aa330:
            colors.append(word(sp + 4))
        elif address == 0x2000020:
            positions.append(list(struct.unpack('<2f', uc.mem_read(word(sp + 4), 8))))
            native_return(1, 4)
        elif address == 0x6b2450:
            animations.append(bytes(uc.mem_read(word(sp + 4), 64)).split(b'\0')[0].decode('ascii'))
            native_return(0, 0x58)
        elif address == 0x51e9f0:
            native_return(0, 4)
        elif address == 0x6874e0:
            refreshes.append(['labels', uc.reg_read(UC_X86_REG_ECX)])
            native_return()
        elif address == 0x6740e0:
            refreshes.append(['pane', word(sp + 4)])
            native_return(popped=4)
        elif address == 0x6ae3b0:
            native_return(widget, 4)
        elif address in (0x68726f, 0x687452):
            mapped = uc.reg_read(UC_X86_REG_EAX)
            if address == 0x687452:
                owned = uc.mem_read(uc.reg_read(UC_X86_REG_EBP) - 0x92, 1)[0]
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

    for address in (0x44ddf0, 0x6cd2a4, 0x6cd068, 0x4b7980, 0x55fca0, 0x55f850, 0x52a520, 0x527d50, 0x531690, 0x5d3610, 0x6ae3b0, 0x68726f, 0x687452, 0x6857d7, 0x6863b6, 0x685802, 0x6863e1, 0x6b2450, 0x51e9f0, 0x6874e0, 0x6740e0, 0x6cd795, 0x6aa9f0, 0x6aa330, 0x2000020):
        uc.hook_add(UC_HOOK_CODE, service, begin=address, end=address)
    for start, end, address, suffix in ((0x4216d0, 0x4216eb, 0x845298, 'PAD'),
                                      (0x421700, 0x42171b, 0x845320, 'KEY')):
        uc.reg_write(UC_X86_REG_ESP, stack)
        uc.emu_start(start, end, count=20)
        if uc.reg_read(UC_X86_REG_EIP) != end or string(address) != suffix:
            raise RuntimeError('Original suffix initialization failed')

    put(stack, stop)
    uc.reg_write(UC_X86_REG_ESP, stack)
    uc.emu_start(0x442f10, stop, count=10000)
    if uc.reg_read(UC_X86_REG_EIP) != stop:
        raise RuntimeError('Original capture action initialization did not return')
    actions = tuple(string(0x84d4f0 + i * 24) for i in range(16))
    inputs = [(-1, -1, -1, -1), (-1, -1, 27, -1), (-1, -1, 65, -1),
              (-1, -1, 0, 65), (-1, -1, 27, 65), (-1, -1, 13, 65),
              (6, -1, 65, -1), (7, -1, -1, -1), (8, -1, 65, -1),
              (0, -1, -1, -1), (22, 29, -1, -1), (28, -1, -1, -1), (39, -1, -1, -1), (4, -1, -1, -1), (-1, -1, 13, -1)]

    def fixture(seed=0):
        tables = [[[(seed + side + bank + i) % 2, 300 + side * 80 + bank * 40 + i]
                 for i in range(20)] for side in range(2) for bank in range(2)]
        for side in range(2):
            tables[side * 2][14][1] = 13
            tables[side * 2 + 1][14][1] = 4
        return tables

    def settings_fixture():
        return {key + suffix + str(side): 'old:' + key
                for key, suffix, side in itertools.product(KEYS, ('KEY', 'PAD'), range(2))}

    keywords = ['OPT_STR_' + name for name in ('UP', 'DOWN', 'LEFT', 'RIGHT', 'LP', 'MP', 'HP',
        'LK', 'MK', 'HK', 'START', 'SELECT', 'MACRO1', 'MACRO2', 'RIGHT_ANALOG_UP', 'RIGHT_ANALOG_DOWN')]
    cases = []
    # First prompt: every single-bind row and unknown row, plus Config All.
    for player, slots, config_all, keyword, inp, layout, waiting in itertools.product(
            range(2), ((0, 1), (1, 0)), range(2), keywords + ['Unknown'],
            ((-1, -1, -1, -1), (8, -1, -1, -1), (4, -1, -1, -1), (-1, -1, 13, 65)),
            ('MediumOptions2P', 'MediumOptions'), range(2)):
        cases.append((player, slots, config_all, 1, 1, inp, 'Up', fixture(),
                      [(False, 65), (True, 8)], settings_fixture(), waiting, 0, keyword, layout))
    # Later prompts and existing prompts must not reinitialize the sequence.
    for player, config_all, action, initialized, inp in itertools.product(
            range(2), range(2), actions, range(2), ((-1, -1, -1, -1), (8, -1, -1, -1))):
        cases.append((player, (0, 1), config_all, 1, 1, inp, action, fixture(),
                      [(True, 8)], {}, 0, initialized, 'OPT_STR_MACRO2', 'MediumOptions2P'))

    def request(case):
        player, slots, config_all, assigned, connected, inp, action, tables, used, values, waiting, initialized, keyword, layout = case
        fields = ['e', *map(str, (player, *slots, config_all, assigned, connected, *inp, actions.index(action), waiting, initialized)), json.dumps(keyword), json.dumps(layout), json.dumps(action)]
        fields += [str(v) for table in tables for binding in table for v in binding]
        fields += [str(len(used)), *[str(int(v)) for binding in used for v in binding], str(len(values))]
        fields += [json.dumps(v) for pair in values.items() for v in pair]
        return ' '.join(fields) + '\n'

    output = subprocess.run([str(args.test.resolve()), '--probe'], input=''.join(map(request, cases)),
                            text=True, capture_output=True, check=True, timeout=120).stdout.splitlines()
    if len(output) != len(cases):
        raise RuntimeError('Missing ported update results')
    failures = []
    for case, line in zip(cases, output):
        player, slots, config_all, assigned, connected, inp, action, tables, used, initial, waiting, initialized, keyword, layout = case
        fields = shlex.split(line)
        expected_transition = list(map(int, fields[:7]))
        intro, title, reposition = int(fields[7]), fields[8], int(fields[9])
        position = list(map(float, fields[10:12]))
        fields = fields[12:]
        expected_status = list(map(int, fields[:4]))
        read_count = int(fields[4])
        expected_reads = fields[5:5 + read_count]
        pos = 5 + read_count
        write_count = int(fields[pos])
        pos += 1
        expected_writes = [fields[i:i + 2] + [0, 1] for i in range(pos, pos + write_count * 2, 2)]
        expected_tail = list(map(int, fields[pos + write_count * 2:]))
        heap, settings, records, reads, writes, calls, pending = 0x2100000, dict(initial), {}, [], [], [], None
        mapped, owned = -1, 0
        skipped, accepted, animations, refreshes = 0, 0, [], []
        titles, colors, positions = [], [], []
        widget, widget_data = allocate(256), allocate(128)
        uc.mem_write(widget, bytes(256))
        uc.mem_write(widget_data, bytes(128))
        put(widget + 0xbc, widget_data)
        uc.mem_write(widget + 0x20, b'\x01')
        vtable = allocate(16)
        put(vtable + 8, 0x2000020)
        put(widget, vtable)
        for side in range(2):
            put(0x842628 + side * 4, slots[side])
            for bank, base in enumerate((0x8420c0, 0x842178)):
                for index, native_slot in enumerate(SLOTS):
                    address = base + side * 0x170 + native_slot * 8
                    flag, code = tables[side * 2 + bank][index]
                    put(address, flag)
                    put(address + 4, code)
        put(0x842000 + player * 4, 3 if assigned else -1)
        uc.mem_write(0xc6d548 + 3, bytes([connected]))
        uc.mem_write(0xc6d200 + 3 * 168, bytes(168))
        uc.mem_write(0xc6ceb8 + 3 * 168, bytes(168))
        uc.mem_write(0xc6c768, bytes(225 * 4))
        uc.mem_write(0xc6c3e4, bytes(225 * 4))
        for key in inp[:2]:
            if key >= 0:
                put(0xc6ceb8 + 3 * 168 + key * 4, 0x3f800000)
        for key in inp[2:]:
            if key >= 0:
                put(0xc6c3e4 + key * 4, 1)
        history = allocate(512)
        put(0xc601d0 + player * 12, history)
        put(0xc601d4 + player * 12, history + len(used) * 8)
        put(0xc601d8 + player * 12, history + 512)
        for i, (flag, code) in enumerate(used):
            put(history + i * 8, int(flag))
            put(history + i * 8 + 4, code)
        handler, panes, glyphs = allocate(0x200), allocate(0xd8), allocate(8)
        uc.mem_write(handler, bytes(0x200))
        uc.mem_write(panes, bytes(0xd8))
        uc.mem_write(glyphs, bytes(8))
        put(0xc601e8, glyphs)
        set_string(handler + 0x8c, layout)
        row = allocate(0xf4)
        uc.mem_write(row, bytes(0xf4))
        set_string(row + 0xac, keyword)
        put(panes + player * 0x6c, row)
        put(handler + 0x60, panes)
        put(handler + 0x6c, 2)
        put(handler + 0x70, 0)
        put(handler + 0x108 + player * 4, actions.index(action))
        for offset, value in ((0x110, initialized), (0x112, config_all), (0x114, 1 - config_all), (0x118, waiting)):
            uc.mem_write(handler + offset + player, bytes([value]))
        uc.mem_write(panes + player * 0x6c + 0x44, b'\x01')
        for i, text in enumerate(actions):
            set_string(0x84d4f0 + i * 24, text)
        action_string = allocate(24)
        set_string(action_string, action)
        put(stack, stop)
        put(stack + 4, 0)  # scene handle is supplied by the UI lookup service
        put(stack + 8, config_all)
        uc.reg_write(UC_X86_REG_ESP, stack)
        uc.reg_write(UC_X86_REG_ECX, handler)
        uc.reg_write(UC_X86_REG_EDX, action_string)
        uc.emu_start(0x684a50, stop, count=2000000)
        if uc.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError('Original capture update did not return')
        flush()
        status = [accepted, owned, mapped, int(word(widget_data + 0x74) == 0xffff0000)]
        transition = [int(any(name.endswith('MenuOutro') for name in animations)), skipped, word(handler + 0x108 + player * 4)]
        transition += [uc.mem_read(handler + offset + player, 1)[0] for offset in (0x110, 0x112, 0x114, 0x118)]
        expected_animations = ([f'P{player + 1}MenuIntro'] if intro else []) + ([f'P{player + 1}MenuOutro'] if expected_transition[0] else [])
        expected_titles = [title] if title else []
        expected_colors = ([0xffffffff] if title else []) + ([0xffff0000] if expected_status[3] else [])
        expected_positions = [position] if reposition else []
        ui = [titles, colors, positions, uc.mem_read(widget + 0x20, 1)[0]]
        expected_ui = [expected_titles, expected_colors, expected_positions, 0 if reposition else 1]
        expected_refreshes = [['labels', player], ['pane', player]] if expected_transition[0] else []
        tail = []
        for side in range(2):
            for base in (0x8420c0, 0x842178):
                for native_slot in SLOTS:
                    address = base + side * 0x170 + native_slot * 8
                    tail.extend((int(uc.mem_read(address, 1)[0] != 0), word(address + 4)))
        end = word(0xc601d4 + player * 12)
        tail.append((end - history) // 8)
        for address in range(history, end, 8):
            tail.extend((int(uc.mem_read(address, 1)[0] != 0), word(address + 4)))
        if ui != expected_ui or transition != expected_transition or animations != expected_animations or refreshes != expected_refreshes or status != expected_status or reads != expected_reads or writes != expected_writes or tail != expected_tail:
            failures.append({'case': case, 'original': [ui, transition, animations, refreshes, status, reads, writes, tail],
                             'ported': [expected_ui, expected_transition, expected_animations, expected_refreshes, expected_status, expected_reads, expected_writes, expected_tail]})
    report = {'original_sha256': DIGEST,
              'test_sha256': hashlib.sha256(args.test.read_bytes()).hexdigest(),
              'cases': len(cases), 'mismatches': len(failures), 'failures': failures}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f'Controls prompt entry: {len(cases)} cases, {len(failures)} mismatches')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
