"""Compare meter arithmetic and opponent/team operands with the original x86 dispatcher."""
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
    args = parser.parse_args()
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
    node, entity, opponent = 0x2100000, 0x2101000, 0x2102000
    stack, stop = 0x201F000, 0x2110000
    emulator.mem_write(entity + 0x2d8, struct.pack("<I", opponent))
    emulator.mem_write(opponent + 0x2d8, struct.pack("<I", entity))
    rng = random.Random(0x6337D0)
    inputs = []
    for flags in (1, 0x11, 0x19):
        for destination in (1, 0x19):
            for opcode in (1, 2, 3, 4, 5, 0x0b, 0x0c, 0x0e, 0x0f):
                for i in range(128):
                    left = rng.choice([0, 0.1, 0.25, 0.75, 1, 99.75, 100, 499.9, 500, rng.uniform(-100, 600)])
                    right = rng.choice([0, 0.1, 0.1875, 0.25, 0.75, 1, 100, rng.uniform(-100, 600)])
                    inputs.append((opcode, flags, 1, destination, bits(left), bits(right), bits(123.25)))
    process = subprocess.run([str(args.runner.resolve()), "--evaluate"], text=True,
        input="".join(" ".join(map(str, case)) + "\n" for case in inputs),
        capture_output=True, check=True, timeout=120)
    results = [int(line) for line in process.stdout.splitlines()]
    if len(results) != len(inputs):
        raise RuntimeError("Runner returned the wrong result count")
    mismatches = []
    for case, actual in zip(inputs, results):
        opcode, left_flags, right_flags, destination_flags, left, right, initial = case
        expression = bytearray(0x24)
        for offset, flags, slot in ((0, left_flags, 0x7d), (8, right_flags, 0x7e), (16, destination_flags, 0x7f)):
            struct.pack_into("<II", expression, offset, flags, slot)
        expression[0x20] = opcode
        emulator.mem_write(node, bytes(expression))
        for address in (entity, opponent):
            emulator.mem_write(address + 0x7d * 4, struct.pack("<III", left, right, initial))
        emulator.mem_write(stack, struct.pack("<II", stop, entity))
        emulator.reg_write(UC_X86_REG_ESP, stack)
        emulator.reg_write(UC_X86_REG_ECX, node)
        emulator.emu_start(0x48c260, stop, count=10000)
        if emulator.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError(f"Native dispatcher did not return for {case}")
        native = struct.unpack("<I", emulator.mem_read(entity + 0x7f * 4, 4))[0]
        if native != actual:
            mismatches.append({"case": case, "native": native, "reconstruction": actual})
    report = {"executable_sha256": sha256, "cases": len(inputs),
        "operand_flags": ["0x01", "0x11", "0x19"], "mismatch_count": len(mismatches),
        "mismatches": mismatches[:20], "scope": "Finite meter arithmetic; current entity, opponent reads and point-team reads/writes; does not prove full-game parity."}
    print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(bool(mismatches))

if __name__ == "__main__":
    raise SystemExit(main())
