"""Compare palette queries with the original x86 code (requires pefile/unicorn).

Use --exe for the verified original game and --runner for foit-palette-test.
Only synthetic palette/entity memory is accessed by the emulated dispatchers.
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


def cases():
    for selected in (0, 1, 3, 30):
        for index in (-2147483648.0, -1.75, -0.75, 0, 1.75, 127.75, 254.75, 255.75, 256, 2147483520.0):
            for channel in (-2147483648.0, -1.75, -0.75, 0, 0.75, 1.75, 2.75, 3, 2147483520.0):
                yield (0, 0x1b, selected, float_bits(index), float_bits(channel))
        for index in range(256):
            for channel in range(3):
                yield (0, 0x1b, selected, float_bits(index), float_bits(channel))
        for requested in (-2147483648.0, -1.75, -0.75, 0, 0.75, 1, 1.75, 3, 3.75, 30, 30.75, 31, 2147483520.0):
            for comparison in (0, 1):
                yield (comparison, 0x32, selected, float_bits(0), float_bits(requested))
    rng = random.Random(0x4A18A0)
    for _ in range(2048):
        selected = rng.randrange(1, 31)
        yield (0, 0x1b, selected, float_bits(rng.uniform(-10, 266)), float_bits(rng.uniform(-3, 6)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--module-dir", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_ECX, UC_X86_REG_EAX, UC_X86_REG_EIP

    data = args.exe.read_bytes()
    sha256 = hashlib.sha256(data).hexdigest()
    if sha256 != EXPECTED_SHA256:
        parser.error("Executable SHA-256 differs from the verified build")
    pe = pefile.PE(data=data)
    emulator = Uc(UC_ARCH_X86, UC_MODE_32)
    base = pe.OPTIONAL_HEADER.ImageBase
    emulator.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
    emulator.mem_write(base, pe.get_memory_mapped_image())
    emulator.mem_map(0x2000000, 0x20000)
    emulator.mem_map(0x2100000, 0x10000)
    node, entity, descriptor, palette, pointers, colors = [0x2100000 + i * 4096 for i in range(6)]
    stack, stop = 0x201F000, 0x2110000
    emulator.mem_write(entity + 0x330, struct.pack("<I", descriptor))
    emulator.mem_write(descriptor + 0x328, struct.pack("<I", palette))
    emulator.mem_write(palette, struct.pack("<III", 64, 256, pointers))
    emulator.mem_write(palette + 0x70, struct.pack("<I", colors))
    emulator.mem_write(pointers, struct.pack("<64I", *([colors] * 64)))
    inputs = list(cases())
    process = subprocess.run([str(args.runner.resolve()), "--evaluate"], text=True,
        input="".join(" ".join(map(str, case)) + "\n" for case in inputs),
        capture_output=True, check=True, timeout=120)
    results = [int(line) for line in process.stdout.splitlines()]
    if len(inputs) != len(results):
        raise RuntimeError("Runner returned the wrong number of results")
    mismatches = []
    previous_palette = None
    for case, actual in zip(inputs, results):
        comparison, opcode, selected, left, right = case
        if selected != previous_palette:
            pixels = bytearray()
            for i in range(256):
                pixels.extend(((i * 7 + selected * 3) & 255, (i * 11 + selected * 5) & 255,
                               (i * 17 + selected * 13) & 255, 255))
            emulator.mem_write(colors, bytes(pixels))
            emulator.mem_write(entity + 0x2d0, bytes([int(selected != 0)]))
            emulator.mem_write(descriptor + 0x330, struct.pack("<i", selected - 1))
            previous_palette = selected
        expression = bytearray(0x24)
        for offset, slot in ((0, 0x7d), (8, 0x7e), (16, 0x7e if comparison else 0x7f)):
            struct.pack_into("<II", expression, offset, 1, slot)
        expression[0x18], expression[0x20] = comparison, opcode
        emulator.mem_write(node, bytes(expression))
        emulator.mem_write(entity + 0x7d * 4, struct.pack("<III", left, right, float_bits(123)))
        emulator.mem_write(stack, struct.pack("<II", stop, entity))
        emulator.reg_write(UC_X86_REG_ESP, stack)
        emulator.reg_write(UC_X86_REG_ECX, node)
        emulator.emu_start(0x48ce00 if comparison else 0x48c260, stop, count=10000)
        if emulator.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError(f"Native dispatcher did not return for {case}")
        native = (emulator.reg_read(UC_X86_REG_EAX) & 255) if comparison else \
            struct.unpack("<I", emulator.mem_read(entity + 0x7f * 4, 4))[0]
        if native != actual:
            mismatches.append({"case": case, "native": native, "reconstruction": actual})
    report = {"executable_sha256": sha256, "cases": len(inputs),
              "assignment_opcodes": ["0x1b", "0x32"], "condition_opcodes": ["0x32"],
              "mismatch_count": len(mismatches), "mismatches": mismatches[:20],
              "scope": "Static BGRA palettes; character/non-character queries; signed-int32 representable arguments."}
    print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(bool(mismatches))


if __name__ == "__main__":
    raise SystemExit(main())
