"""Compare capture operand arithmetic with the pinned original x86 dispatcher."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct
import subprocess
import sys

EXPECTED_SHA256 = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def bits(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--module-dir", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--relation", choices=["capture","contact"], default="capture")
    args = parser.parse_args()
    related = 0x80 if args.relation == "contact" else 0x40
    operand_flags = (1, related | 1, 0x20, related | 0x20)
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_ECX, UC_X86_REG_EIP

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
    node, entity, victim = 0x2100000, 0x2101000, 0x2102000
    stack, stop = 0x201F000, 0x2110000
    emulator.mem_write(entity + (0x2e0 if args.relation == "contact" else 0x2dc), struct.pack("<I", victim))
    for address, defaults in ((entity, 0x2103000), (victim, 0x2104000)):
        emulator.mem_write(address + 0x2e8, struct.pack("<I", defaults))
    rng = random.Random(0x4978C0)
    inputs = []
    for af in operand_flags:
        for bf in operand_flags:
            for df in operand_flags:
                for opcode in (1, 2, 3, 4, 5, 8, 0x0b, 0x0c, 0x0e, 0x0f):
                    if opcode == 8 and af & 0x20:
                        continue  # The native default query accepts slots, not bits.
                    for _ in range(32):
                        values = [rng.choice([0, 0.25, -0.75, 1, -1, 34, rng.uniform(-100, 100)]) for _ in range(3)]
                        inputs.append((opcode, af, bf, df, *map(bits, values)))
    # Append word destinations without changing the original random corpus.
    for df in (0x22, related | 0x22):
        for af in operand_flags:
            for value in (0, 0.75, -0.75, 1, -1, 42):
                inputs.append((1, af, 1, df, bits(value), bits(1), bits(0)))
    result = subprocess.run([str(args.runner.resolve()), "--evaluate-contact" if args.relation == "contact" else "--evaluate"], text=True,
        input="".join(" ".join(map(str, case)) + "\n" for case in inputs),
        capture_output=True, check=True, timeout=120)
    results = [int(line) for line in result.stdout.splitlines()]
    if len(results) != len(inputs):
        raise RuntimeError("Runner returned the wrong result count")
    mismatches = []
    for case, actual in zip(inputs, results):
        opcode, af, bf, df, av, bv, dv = case
        expression = bytearray(0x24)
        for offset, flags, slot, bit in ((0, af, 0x7d, 2), (8, bf, 0x7e, 3), (16, df, 0x7f, 4)):
            struct.pack_into("<II", expression, offset, flags, bits(float(bit)) if flags & 0x20 else slot)
        expression[0x20] = opcode
        emulator.mem_write(node, bytes(expression))
        mask = sum(1 << index for index, value in ((2, av), (3, bv), (4, dv))
                   if struct.unpack("<f", struct.pack("<I", value))[0] != 0)
        for address in (entity, victim):
            emulator.mem_write(address + 0x7d * 4, struct.pack("<III", av, bv, dv))
            emulator.mem_write(address + 0x2c4, struct.pack("<III", mask, 0, 0))
        emulator.mem_write(0x2103000 + 0x7d * 4, struct.pack("<I", av))
        emulator.mem_write(0x2104000 + 0x7d * 4, struct.pack("<I", bv))
        if opcode == 8:
            for address, value in ((entity, av), (victim, bv)):
                live = struct.unpack("<f", struct.pack("<I", value))[0] * 2
                emulator.mem_write(address + 0x7d * 4, struct.pack("<f", live))
        emulator.mem_write(stack, struct.pack("<II", stop, entity))
        emulator.reg_write(UC_X86_REG_ESP, stack)
        emulator.reg_write(UC_X86_REG_ECX, node)
        emulator.emu_start(0x48c260, stop, count=10000)
        if emulator.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError(f"Native dispatcher did not return for {case}")
        destination = victim if df & related else entity
        if df & 0x22 == 0x22:
            native = struct.unpack("<I", emulator.mem_read(destination + 0x2c4, 4))[0]
        elif df & 0x20:
            native = bits(float(bool(struct.unpack("<I", emulator.mem_read(destination + 0x2c4, 4))[0] & 16)))
        else:
            native = struct.unpack("<I", emulator.mem_read(destination + 0x7f * 4, 4))[0]
        if native != actual:
            mismatches.append({"case": case, "native": native, "reconstruction": actual})
    report = {"executable_sha256": sha256, "cases": len(inputs),
        "relation": args.relation, "word_cases": sum((case[3] & 0x22) == 0x22 for case in inputs),
        "operand_flags": [hex(flag) for flag in operand_flags], "mismatch_count": len(mismatches),
        "mismatches": mismatches[:20],
        "scope": "Finite arithmetic and default-value queries with self/related slots and bits; excludes attachment, damage scaling and full-match parity."}
    print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(bool(mismatches))


if __name__ == "__main__":
    raise SystemExit(main())
