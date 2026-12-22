"""Compare Controls capture predicates/selectors with the original x86 code.

Runs complete FUN_00454e70, FUN_00458150 (including FUN_0051e8e0),
FUN_00458620, and FUN_00686ba0 from input detection through duplicate
rejection or assignment handoff, including native capture-history appends.
No input services are stubbed. This does not certify assignment, persistence,
SDL/native slot conversion, device hardware or the Controls screen.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct
import subprocess
import sys

DIGEST = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--test", type=Path, required=True)
    parser.add_argument("--module-dir", type=Path)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBP, UC_X86_REG_EBX,
                                  UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_ESP,
                                  UC_X86_REG_EIP)

    raw = args.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        parser.error("Original executable differs from the pinned build")
    # Every native slot with thresholds below/at/above 0.5, infinities and NaN;
    # assigned/disconnected and direction-filter states; all pair priorities.
    float_bits = [0xbf800000, 0, 0x3effffff, 0x3f000000, 0x3f000001,
                  0x3f800000, 0x7f800000, 0x7fc00000]
    cases = []
    for assigned, connected, directions in itertools.product(range(2), repeat=3):
        for index in range(42):
            for before, after in itertools.product(float_bits, repeat=2):
                cases.append(('p', assigned, connected, directions, index, before, after, -1))
    for directions, first, second in itertools.product(range(2), range(42), range(42)):
        cases.append(('p', 1, 1, directions, first, 0, 0x3f800000, second))
    for index in range(225):
        for before, after in itertools.product((-1, 0, 1, 2), repeat=2):
            cases.append(('k', index, before, after, -1))
        # An allowed letter plus every key proves the independent full scan.
        cases.append(('k', index, 0, 1, 65))
    payload = ''.join(' '.join(map(str, case)) + '\n' for case in cases)
    result = subprocess.run([str(args.test.resolve()), '--probe'], input=payload,
                            text=True, capture_output=True, check=True, timeout=60)
    ported = [tuple(map(int, line.split())) for line in result.stdout.splitlines()]
    if len(ported) != len(cases) or any(len(row) != 2 for row in ported):
        raise ValueError("Missing or malformed ported capture results")

    flow_cases = []
    histories = [[], [(0, 8)], [(1, 8)], [(0, 65)], [(1, 65)],
                 [(1, 41)], [(0, 41)], [(0, 37), (1, 13), (0, 8)],
                 [(int(i % 2 == 0), i) for i in range(42)]]
    for all_inputs, pad_slot, key_slot, used in itertools.product(
            range(2), range(-1, 42), (-1, 8, 13, 27, 32, 37, 41, 65, 186, 224), histories):
        flow_cases.append((all_inputs, pad_slot, key_slot, used))
    flow_payload = ''.join(' '.join(map(str, ['c', all_inputs, pad_slot, key_slot, len(used),
                           *(v for entry in used for v in entry)])) + '\n'
                           for all_inputs, pad_slot, key_slot, used in flow_cases)
    result = subprocess.run([str(args.test.resolve()), '--probe'], input=flow_payload,
                            text=True, capture_output=True, check=True, timeout=60)
    ported_flows = [tuple(map(int, line.split())) for line in result.stdout.splitlines()]
    if len(ported_flows) != len(flow_cases):
        raise ValueError("Missing ported capture-flow results")

    pe = pefile.PE(data=raw)
    uc = Uc(UC_ARCH_X86, UC_MODE_32)
    image = pe.OPTIONAL_HEADER
    uc.mem_map(image.ImageBase, (image.SizeOfImage + 4095) & ~4095)
    uc.mem_write(image.ImageBase, pe.get_memory_mapped_image())
    stack, stop = 0x2100000, 0x2000000
    uc.mem_map(stack, 0x10000)
    uc.mem_map(stop, 0x1000)
    word = lambda address, value: uc.mem_write(address, struct.pack('<I', value & 0xffffffff))
    read_word = lambda address: struct.unpack('<I', uc.mem_read(address, 4))[0]
    gate_mode, gate_result = False, None
    flow_mode, flow_result = False, None

    def observe(machine, address, size, data):
        nonlocal gate_result, flow_result
        if flow_mode:
            frame = stack + 0x8000
            if address == 0x6871e1:
                flow_result = (0, -1)  # no eligible input
            elif address == 0x686f62:
                flow_result = (1, read_word(frame - 0x9c))  # pad duplicate
            elif address == 0x6872cf:
                flow_result = (1, read_word(frame - 0xa4))  # keyboard duplicate
            elif address == 0x687261:
                flow_result = (2, read_word(frame - 0x9c))  # pad assignment handoff
            elif address == 0x687436:
                flow_result = (3, read_word(frame - 0xa4))  # keyboard assignment handoff
            if flow_result is not None:
                machine.emu_stop()
            return
        if gate_mode and address in (0x686ed3, 0x686e6d):
            gate_result = int(address == 0x686ed3)
            machine.emu_stop()

    uc.hook_add(UC_HOOK_CODE, observe, begin=0x686d58, end=0x687436)

    def run(address, directions=0):
        uc.reg_write(UC_X86_REG_EAX, 0)
        uc.reg_write(UC_X86_REG_ECX, 0)  # player zero, mapped to device three
        uc.reg_write(UC_X86_REG_EDX, directions)
        uc.reg_write(UC_X86_REG_ESP, stack + 0x7000)
        uc.reg_write(UC_X86_REG_EBP, stack + 0x8000)
        word(stack + 0x7000, stop)
        word(stack + 0x8000 - 0x98, 0)
        uc.emu_start(address, stop, count=10000)
        if not gate_mode and not flow_mode and uc.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError(f"Original function {address:x} did not return")
        return uc.reg_read(UC_X86_REG_EAX)

    failures = []
    counts = {'pad': 0, 'keyboard': 0, 'capture_flow': 0}
    for case, expected in zip(cases, ported):
        if case[0] == 'p':
            _, assigned, connected, directions, index, before, after, second = case
            previous, current = [0] * 42, [0] * 42
            previous[index], current[index] = before, after
            if second >= 0:
                current[second] = 0x3f800000
            word(0x842000, 3 if assigned else -1)
            uc.mem_write(0xc6d548 + 3, bytes([connected]))
            uc.mem_write(0xc6d200 + 3 * 168, struct.pack('<42I', *previous))
            uc.mem_write(0xc6ceb8 + 3 * 168, struct.pack('<42I', *current))
            gate_mode, gate_result = True, None
            run(0x686d58)
            if gate_result is None:
                raise RuntimeError("Original capture gate did not reach either exit")
            gate_mode = False
            actual = (gate_result, run(0x454e70, directions))
            counts['pad'] += 1
        else:
            _, index, before, after, second = case
            previous, current = [0] * 225, [0] * 225
            previous[index], current[index] = before, after
            if second >= 0:
                current[second] = 1
            uc.mem_write(0xc6c768, struct.pack('<225i', *previous))
            uc.mem_write(0xc6c3e4, struct.pack('<225i', *current))
            actual = (run(0x458150) & 255, run(0x458620))
            counts['keyboard'] += 1
        if actual != expected:
            failures.append({'case': case, 'original': actual, 'ported': expected})

    gate_mode, flow_mode = False, True
    for case, expected in zip(flow_cases, ported_flows):
        all_inputs, pad_slot, key_slot, used = case
        pad, keys = [0] * 42, [0] * 225
        if pad_slot >= 0:
            pad[pad_slot] = 0x3f800000
        if key_slot >= 0:
            keys[key_slot] = 1
        word(0x842000, 3)
        uc.mem_write(0xc6d548 + 3, b'\x01')
        uc.mem_write(0xc6d200 + 3 * 168, bytes(168))
        uc.mem_write(0xc6ceb8 + 3 * 168, struct.pack('<42I', *pad))
        uc.mem_write(0xc6c768, bytes(900))
        uc.mem_write(0xc6c3e4, struct.pack('<225i', *keys))
        begin = stop + 0x100
        for index, (gamepad, code) in enumerate(used):
            word(begin + index * 8, gamepad)
            word(begin + index * 8 + 4, code)
        word(0xc601d0, begin)
        word(0xc601d4, begin + len(used) * 8)
        word(0xc601d8, stop + 0xf00)  # spare capacity: execute native append
        uc.reg_write(UC_X86_REG_EBX, stack + 0x9000)
        word(stack + 0x900c, all_inputs)
        word(stack + 0x8000 - 0xa0, 0)
        flow_result = None
        run(0x686d58)
        if flow_result is None:
            raise RuntimeError("Original capture flow did not reach a checked handoff")
        size = (read_word(0xc601d4) - begin) // 8
        history = []
        for index in range(size):
            history.extend((int(uc.mem_read(begin + index * 8, 1)[0] != 0),
                            read_word(begin + index * 8 + 4)))
        actual = (*flow_result, size, *history)
        counts['capture_flow'] += 1
        if actual != expected:
            failures.append({'flow_case': case, 'original': actual, 'ported': expected})
    report = {'original_sha256': DIGEST,
              'test_sha256': hashlib.sha256(args.test.read_bytes()).hexdigest(),
              'cases': len(cases) + len(flow_cases), 'groups': counts, 'mismatches': len(failures),
              'failures': failures}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f"Controls capture: {report['cases']} cases, {len(failures)} mismatches")
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
