"""Compare unclipped fighter physics with the original Windows x86 executable.

Executes the physics block inside FUN_0049a7f0, after authored move/record
scripts and before capture/collision handling. Profiles are read from each
character's original FOIT definition by movement-data-test.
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


def bits(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--module-dir", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn.x86_const import (UC_X86_REG_ESI, UC_X86_REG_EBP,
        UC_X86_REG_ESP, UC_X86_REG_EIP, UC_X86_REG_XMM4, UC_X86_REG_MXCSR)

    data = args.exe.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        parser.error("Executable SHA-256 differs from the verified build")
    pe = pefile.PE(data=data)
    emulator = Uc(UC_ARCH_X86, UC_MODE_32)
    base = pe.OPTIONAL_HEADER.ImageBase
    emulator.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
    emulator.mem_write(base, pe.get_memory_mapped_image())
    entity, stack = 0x2000000, 0x201f000
    emulator.mem_map(entity, 0x20000)
    runner = str(args.runner.resolve())
    profiles = subprocess.run([runner, str(args.data.resolve()), "--profiles"],
        text=True, capture_output=True, check=True, timeout=120).stdout.splitlines()
    rng = random.Random(0x49A7F0)
    cases = []
    roster = []
    for line in profiles:
        name, gravity, friction, jumps, dashes, lockout, timer, timer2 = line.split()
        roster.append({"name": name, "gravity_bits": int(gravity), "friction_bits": int(friction),
            "extra_jumps": int(jumps), "air_dashes": int(dashes), "lockout": int(lockout)})
        for g, f in ((int(gravity), int(friction)), (bits(0.875), bits(0.625)),
                     (bits(0), bits(0)), (bits(2.5), bits(-0.5))):
            for mode in range(5):
                for facing in (1, -1):
                    for vx in (-20, -1.5, -0.5, -0.0, 0, 0.5, 1.5, 20,
                               *[rng.uniform(-40, 40) for _ in range(4)]):
                        for vy in (-20, 0, 32):
                            case = [g, f, bits(mode), bits(facing), bits(vx), bits(vy),
                                    bits(1000), bits(1000)]
                            cases.append((name, case))
    if len(roster) != 18 or len({entry["name"] for entry in roster}) != 18:
        raise RuntimeError("Expected 18 distinct original character profiles")
    result = subprocess.run([runner, "--integrate"], text=True, capture_output=True,
        input="".join(" ".join(map(str, case)) + "\n" for _, case in cases),
        check=True, timeout=120)
    results = [list(map(int, line.split())) for line in result.stdout.splitlines()]
    if len(results) != len(cases):
        raise RuntimeError("Runner returned the wrong physics result count")
    mismatches = []
    for (name, case), actual in zip(cases, results):
        emulator.mem_write(entity, bytes(0x400))
        for offset, value in zip((0xd8, 0xdc, 0xec, 0xe0, 0x278, 0x27c, 0x328, 0x32c), case):
            emulator.mem_write(entity + offset, struct.pack("<I", value))
        emulator.reg_write(UC_X86_REG_ESI, entity)
        emulator.reg_write(UC_X86_REG_EBP, stack)
        emulator.reg_write(UC_X86_REG_ESP, stack - 0x400)
        emulator.reg_write(UC_X86_REG_XMM4, 0)
        emulator.reg_write(UC_X86_REG_MXCSR, 0x1f80)
        emulator.emu_start(0x49ba6c, 0x49bb7d, count=1000)
        if emulator.reg_read(UC_X86_REG_EIP) != 0x49bb7d:
            raise RuntimeError("Native physics block did not reach its expected end")
        native = [struct.unpack("<I", emulator.mem_read(entity + offset, 4))[0]
                  for offset in (0x328, 0x32c, 0x278, 0x27c)]
        if native != actual:
            mismatches.append({"character": name, "case": case, "native": native,
                "reconstruction": actual})
    report = {"executable_sha256": digest, "profiles": roster, "cases": len(cases),
        "mismatch_count": len(mismatches), "mismatches": mismatches[:20],
        "scope": "Original unclipped physics, modes 0..4, both facings, original and modified gravity/friction. Excludes floor/stage collision, move/input dispatch and full-match parity."}
    print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(bool(mismatches))


if __name__ == "__main__":
    raise SystemExit(main())
