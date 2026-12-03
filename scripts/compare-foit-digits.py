"""Compare reconstructed decimal operations with the original x86 dispatchers.

Requires pefile and unicorn. Build foit-digits-test, then pass --exe pointing
to the original SkullGirls.exe and --runner to the built test executable.
The original instructions run only in Unicorn, with synthetic script/entity
memory. No game process is started and the original files are never modified.
"""

import argparse
import hashlib
import json
from pathlib import Path
import random
import struct
import subprocess
import sys


EXPECTED_SHA256 = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def float_bits(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]


def test_cases():
    sources = [-2147483648.0, -123.75, -0.75, -0.0, 0.0, 1.0, 9.75,
               10.0, 99.75, 100.0, 123.75, 1234567.75, 987654336.0,
               1000000000.0, 2147483520.0]
    for position in range(1, 10):
        sources.extend((10 ** position - 1, 10 ** position, 10 ** position + 1))
    thresholds = [-2147483648.0, -1.75, -0.75, 0.0, 0.75, 1.75,
                  3.75, 4.0, 4.75, 5.75, 9.75, 10.75, 2147483520.0]
    for left in sorted({float_bits(value) for value in sources}):
        for opcode in range(0x37, 0x41):
            # B is resolved, but not converted or used by digit extraction.
            for right in (0.0, -1.75, 2147483648.0):
                yield (0, opcode, left, float_bits(right))
        for right in thresholds:
            for opcode in range(0x41, 0x73):
                for comparison in (0, 1):
                    yield (comparison, opcode, left, float_bits(right))
    rng = random.Random(0x5D4A60)
    for _ in range(2048):
        opcode = rng.randrange(0x37, 0x73)
        comparison = int(opcode >= 0x41 and rng.randrange(2))
        left = float_bits(rng.uniform(-2147483648.0, 2147483520.0))
        right = float_bits(rng.uniform(-2.0, 12.0))
        yield (comparison, opcode, left, right)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--module-dir", type=Path, help="Optional directory containing pefile/unicorn")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_ECX, UC_X86_REG_EAX, UC_X86_REG_EIP

    executable = args.exe.read_bytes()
    sha256 = hashlib.sha256(executable).hexdigest()
    if sha256 != EXPECTED_SHA256:
        parser.error("Executable SHA-256 differs from the build verified for these function addresses")
    pe = pefile.PE(data=executable)
    base = pe.OPTIONAL_HEADER.ImageBase
    emulator = Uc(UC_ARCH_X86, UC_MODE_32)
    emulator.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
    emulator.mem_write(base, pe.get_memory_mapped_image())
    emulator.mem_map(0x2000000, 0x20000)
    emulator.mem_map(0x2100000, 0x10000)
    expression, entity, stack, stop = 0x2100000, 0x2101000, 0x201F000, 0x2110000

    cases = list(test_cases())
    process = subprocess.run([str(args.runner.resolve()), "--evaluate"],
                             input="".join(" ".join(map(str, case)) + "\n" for case in cases),
                             text=True, capture_output=True, check=True, timeout=120)
    results = [int(line) for line in process.stdout.splitlines()]
    if len(results) != len(cases):
        raise RuntimeError(f"Runner returned {len(results)} results for {len(cases)} cases")
    mismatches = []
    for case, actual in zip(cases, results):
        comparison, opcode, left, right = case
        node = bytearray(0x24)
        struct.pack_into("<II", node, 0, 1, 0x7D)
        struct.pack_into("<II", node, 8, 1, 0x7E)
        struct.pack_into("<II", node, 16, 1, 0x7E if comparison else 0x7F)
        node[0x18], node[0x20] = comparison, opcode
        emulator.mem_write(expression, bytes(node))
        emulator.mem_write(entity + 0x7D * 4, struct.pack("<III", left, right, float_bits(123.0)))
        emulator.mem_write(stack, struct.pack("<II", stop, entity))
        emulator.reg_write(UC_X86_REG_ESP, stack)
        emulator.reg_write(UC_X86_REG_ECX, expression)
        emulator.emu_start(0x48CE00 if comparison else 0x48C260, stop, count=10000)
        if emulator.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError(f"Native dispatcher did not return for {case}")
        native = (emulator.reg_read(UC_X86_REG_EAX) & 0xFF) if comparison else \
            struct.unpack("<I", emulator.mem_read(entity + 0x7F * 4, 4))[0]
        if actual != native:
            mismatches.append({"case": case, "native": native, "reconstruction": actual})
    report = {"executable_sha256": sha256, "cases": len(cases),
              "assignment_opcodes": 60, "condition_opcodes": 50,
              "mismatch_count": len(mismatches), "mismatches": mismatches[:20],
              "scope": "Synthetic local numeric slots; representable signed-int32 source/threshold conversions."}
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return int(bool(mismatches))


if __name__ == "__main__":
    raise SystemExit(main())
