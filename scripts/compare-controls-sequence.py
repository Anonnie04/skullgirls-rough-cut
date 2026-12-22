"""Compare the original Controls sequence selector and release predicate.

Runs complete FUN_00458370 and the exact 006839cc..00683a35 release-gate
branch of FUN_006836d0. Predicate fixtures supply already-computed menu packet
gates/direction state. No claim is made about the rest of either UI handler.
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
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESI,
                                  UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP, UC_X86_REG_EIP)
    raw = args.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        parser.error('Original executable differs from pinned build')
    pe = pefile.PE(data=raw)
    uc = Uc(UC_ARCH_X86, UC_MODE_32)
    image = pe.OPTIONAL_HEADER
    uc.mem_map(image.ImageBase, (image.SizeOfImage + 4095) & ~4095)
    uc.mem_write(image.ImageBase, pe.get_memory_mapped_image())
    uc.mem_map(0x2000000, 0x200000)
    stop, stack, frame, handler, horizontal_address = 0x2000000, 0x20f0000, 0x20e0000, 0x2100000, 0x2101000
    put = lambda a, v: uc.mem_write(a, struct.pack('<I', v & 0xffffffff))
    allowed = None

    def exit_gate(machine, address, size, data):
        nonlocal allowed
        allowed = int(address == 0x683a35)
        machine.emu_stop()

    for address in (0x683a35, 0x683d9c):
        uc.hook_add(UC_HOOK_CODE, exit_gate, begin=address, end=address)

    cases = [('q', i, -1, before, after) for i, before, after in
             itertools.product(range(225), (-1, 0, 1, 2), (-1, 0, 1, 2))]
    cases += [('q', first, second, 0, 1) for first, second in itertools.product(range(225), repeat=2)]
    cases.append(('q', -1, -1, 0, 0))
    for waiting, gates, pad, key, horizontal, vertical in itertools.product(
            range(2), itertools.product(range(2), repeat=4), (0, 40, 41), (13, 34, 224), (-1, 0, 1), (-1, 0, 1)):
        cases.append(('w', waiting, *gates, pad, key, horizontal, vertical))
    payload = ''.join(' '.join(map(str, case)) + '\n' for case in cases)
    output = subprocess.run([str(args.test.resolve()), '--probe'], input=payload,
                            text=True, capture_output=True, check=True, timeout=120).stdout.splitlines()
    if len(output) != len(cases):
        raise RuntimeError('Missing ported sequence results')
    failures = []
    for case, line in zip(cases, output):
        expected = list(map(int, line.split()))
        if case[0] == 'q':
            _, first, second, before, after = case
            previous, current = [0] * 225, [0] * 225
            if first >= 0:
                previous[first], current[first] = before, after
            if second >= 0:
                current[second] = 1
            uc.mem_write(0xc6c768, struct.pack('<225i', *previous))
            uc.mem_write(0xc6c3e4, struct.pack('<225i', *current))
            put(stack, stop)
            uc.reg_write(UC_X86_REG_ESP, stack)
            uc.emu_start(0x458370, stop, count=10000)
            if uc.reg_read(UC_X86_REG_EIP) != stop:
                raise RuntimeError('Original sequence key selector did not return')
            actual = [uc.reg_read(UC_X86_REG_EAX)]
            if actual != expected:
                failures.append({'case': case, 'original': actual, 'ported': expected})
        else:
            _, waiting, g0, g1, g2, g3, pad, key, horizontal, vertical = case
            for pane, player in itertools.product(range(2), repeat=2):
                uc.mem_write(handler + pane + 0x118, bytes([waiting]))
                for offset, value in ((0x46, g0), (0x47, g1), (0x45, g2), (0x48, g3)):
                    uc.mem_write(frame - offset, bytes([value]))
                put(frame - 0x70, pad)
                put(frame - 0x74, key)
                put(frame + player * 4 - 0x60, vertical)
                put(frame - 0x50, horizontal_address)
                put(horizontal_address, horizontal)
                uc.reg_write(UC_X86_REG_EBP, frame)
                uc.reg_write(UC_X86_REG_ESI, handler)
                uc.reg_write(UC_X86_REG_EDI, pane)
                uc.reg_write(UC_X86_REG_ECX, player)
                allowed = None
                uc.emu_start(0x6839cc, stop, count=100)
                if allowed is None:
                    raise RuntimeError('Original release predicate did not reach either exit')
                actual = [allowed, uc.mem_read(handler + pane + 0x118, 1)[0]]
                if actual != expected:
                    failures.append({'case': case, 'pane': pane, 'player': player, 'original': actual, 'ported': expected})
    selectors = sum(c[0] == 'q' for c in cases)
    gates = sum(c[0] == 'w' for c in cases) * 4
    report = {'original_sha256': DIGEST,
              'test_sha256': hashlib.sha256(args.test.read_bytes()).hexdigest(),
              'cases': selectors + gates, 'groups': {'selector': selectors, 'release_gate': gates},
              'mismatches': len(failures), 'failures': failures}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f'Controls sequence prerequisites: {selectors + gates} cases, {len(failures)} mismatches')
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
