"""Compare configurable gameplay input with complete original x86 functions.

Executes 004544B0, 004545B0 and their original table lookup, analog fallback
and mode queries. No input or mode query is stubbed. This proves consumption
of configured banks, not SDL conversion, hardware, a Controls screen or saves.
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
ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cases():
    floats = (0xbf800000, 0, 0x3effffff, 0x3f000000, 0x3f000001,
              0x3f800000, 0x7f800000, 0x7fc00000)
    policies = ((0, 0), (0, 1), (1, 0), (1, 1))
    for player, assigned, connected, code, value in itertools.product(
            range(2), range(2), range(2), range(42), floats):
        pad = [0] * 42
        pad[code] = value
        yield dict(group='pad', kind='b', player=player, slot=player, action=0,
                   assigned=assigned, connected=connected, policy=(0, 0),
                   pad=pad, keys=[0] * 225, binding=(1, code))
    for player, code, value, fallback in itertools.product(range(2), range(4), floats, floats):
        pad = [0] * 42
        pad[code] = value
        pad[(25, 24, 22, 23)[code]] = fallback
        yield dict(group='analog_fallback', kind='b', player=player, slot=player, action=0,
                   assigned=1, connected=1, policy=(0, 0), pad=pad,
                   keys=[0] * 225, binding=(1, code))
    for player, device, policy, code, value in itertools.product(
            range(2), ((0, 0), (1, 0), (1, 1)), policies, range(225), (-1, 0, 1, 2)):
        keys = [0] * 225
        keys[code] = value
        yield dict(group='keyboard', kind='b', player=player, slot=player, action=0,
                   assigned=device[0], connected=device[1], policy=policy,
                   pad=[0] * 42, keys=keys, binding=(0, code))
    # Distinct keyboard ownership, every action, both bank flags, each bank
    # held separately/together, and a disconnected or restricted device.
    for player, slot, action, flags, pressed, mode in itertools.product(
            range(2), (-1, 0, 1), range(21), itertools.product(range(2), repeat=2),
            range(4), range(4)):
        tables = [[[(bank % 2), 41 if bank % 2 else 223] for _ in range(20)] for bank in range(4)]
        target = action if action < 20 else 8
        keyboard_bank = (slot if slot >= 0 else player) * 2
        tables[keyboard_bank][target] = [flags[0], 8 if flags[0] else 65]
        tables[player * 2 + 1][target] = [flags[1], 9 if flags[1] else 66]
        pad, keys = [0] * 42, [0] * 225
        if pressed & 1:
            if flags[0]: pad[8] = 0x3f800000
            else: keys[65] = 1
        if pressed & 2:
            if flags[1]: pad[9] = 0x3f800000
            else: keys[66] = 1
        yield dict(group='action_banks', kind='a', player=player, slot=slot, action=action,
                   assigned=1, connected=int(mode != 1), policy=(int(mode >= 2), int(mode == 3)),
                   pad=pad, keys=keys, tables=tables)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exe', type=Path, required=True)
    parser.add_argument('--test', type=Path, required=True)
    parser.add_argument('--module-dir', type=Path)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    if args.module_dir: sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_ESP, UC_X86_REG_EIP
    raw = args.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        parser.error('Original executable differs from pinned build')
    pe = pefile.PE(data=raw)
    uc = Uc(UC_ARCH_X86, UC_MODE_32)
    image = pe.OPTIONAL_HEADER
    uc.mem_map(image.ImageBase, (image.SizeOfImage + 4095) & ~4095)
    uc.mem_write(image.ImageBase, pe.get_memory_mapped_image())
    uc.mem_map(0, 4096)  # Original initialized singleton uses its native SEH frame.
    uc.mem_map(0x2000000, 0x200000)
    stop, stack, scene, manager = 0x2000000, 0x20f0000, 0x2100000, 0x2110000
    put = lambda a, v: uc.mem_write(a, struct.pack('<I', v & 0xffffffff))
    put(0xc5d33c, manager)
    put(0xc5ea4c, scene)
    put(scene + 0x174, 2)
    put(scene + 0x168, 4)
    put(scene + 0x3b0, 7)
    uc.mem_write(0xc5ea56, b'\0')
    put(manager + 0x24, 0)
    put(manager + 0x2c, 1)
    inputs = list(cases())
    lines = []
    for case in inputs:
        fields = [case['kind'], case['player'], case['action'], case['slot'],
                  case['assigned'], case['connected'], *case['policy'], *case['pad'], *case['keys']]
        if case['kind'] == 'b': fields.extend(case['binding'])
        else: fields.extend(v for table in case['tables'] for binding in table for v in binding)
        lines.append(' '.join(map(str, fields)) + '\n')
    payload = ''.join(lines)
    result = subprocess.run([str(args.test.resolve())], input=payload, text=True,
                            capture_output=True, check=True, timeout=180)
    ported = [int(line) for line in result.stdout.splitlines()]
    if len(ported) != len(inputs): raise RuntimeError('Missing ported input results')
    failures, counts = [], {}
    for case, expected in zip(inputs, ported):
        player = case['player']
        put(0x842000 + player * 4, 3 if case['assigned'] else -1)
        uc.mem_write(0xc6d547, b'\0')  # Unassigned native pad reads no live device.
        uc.mem_write(0xc6d548 + 3, bytes([case['connected']]))
        uc.mem_write(0xc6ceb8 + 3 * 168, struct.pack('<42I', *case['pad']))
        uc.mem_write(0xc6c3e4, struct.pack('<225i', *case['keys']))
        uc.mem_write(0xc5ea27, bytes([case['policy'][0]]))
        put(manager + 0x18, case['policy'][1])
        put(stack, stop)
        uc.reg_write(UC_X86_REG_ESP, stack)
        uc.reg_write(UC_X86_REG_ECX, player)
        if case['kind'] == 'b':
            put(stack + 4, case['binding'][0])
            put(stack + 8, case['binding'][1])
            address = 0x4544b0
        else:
            put(0x842628 + player * 4, case['slot'])
            for side in range(2):
                for bank, base in enumerate((0x8420c0, 0x842178)):
                    for index, native_slot in enumerate(SLOTS):
                        target = base + side * 0x170 + native_slot * 8
                        flag, code = case['tables'][side * 2 + bank][index]
                        put(target, flag)
                        put(target + 4, code)
            uc.reg_write(UC_X86_REG_EDX, case['action'])
            address = 0x4545b0
        uc.emu_start(address, stop, count=10000)
        if uc.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError(f'Original input function {address:x} did not return')
        actual = uc.reg_read(UC_X86_REG_EAX)
        counts[case['group']] = counts.get(case['group'], 0) + 1
        if actual != expected:
            failures.append(dict(case=case, original=actual, ported=expected))
    report = dict(original_sha256=DIGEST, test_sha256=sha(args.test),
                  source_sha256={str(p.relative_to(ROOT)): sha(p) for p in
                                 (Path(__file__).resolve(), ROOT/'src/original_controls_input.hpp',
                                  ROOT/'tests/original_controls_input_test.cpp')},
                  functions=['004544B0', '004545B0'], native_dependencies=['00453A60', '0051E940', '0046A090', '0046AA80', '0046BD00'],
                  input_sha256=hashlib.sha256(payload.encode()).hexdigest(),
                  cases=len(inputs), groups=counts, mismatches=len(failures), failures=failures)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f'Controls gameplay input: {len(inputs)} cases, {len(failures)} mismatches', flush=True)
    return int(bool(failures))


if __name__ == '__main__':
    raise SystemExit(main())
