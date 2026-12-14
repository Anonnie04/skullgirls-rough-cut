"""Compare character motion, child edge flags and contact flags with the installed executable."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys


VERIFIED = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("exe", "runner", "data", "module-dir", "report"):
        parser.add_argument("--" + option, type=Path, required=option in ("exe", "runner", "data"))
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ESI, UC_X86_REG_EIP,
                                    UC_X86_REG_EAX, UC_X86_REG_ECX,
                                    UC_X86_REG_ESP, UC_X86_REG_MXCSR)

    image = args.exe.read_bytes()
    if hashlib.sha256(image).hexdigest() != VERIFIED:
        parser.error("The executable differs from the verified comparison build")
    pe = pefile.PE(data=image)
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    base = pe.OPTIONAL_HEADER.ImageBase
    cpu.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
    cpu.mem_write(base, pe.get_memory_mapped_image())
    entity, definition, camera, stack = 0x2000000, 0x2001000, 0x2002000, 0x2010000
    cpu.mem_map(entity, 0x20000)
    cpu.reg_write(UC_X86_REG_MXCSR, 0x1F80)
    cpu.reg_write(UC_X86_REG_EBP, stack)
    cpu.reg_write(UC_X86_REG_ESP, stack - 0x400)
    cpu.reg_write(UC_X86_REG_ESI, entity)
    cpu.mem_write(0xC5EA4C, struct.pack("<I", camera))
    stage = entity + 0x4000
    cpu.mem_write(0xC5D9F8, struct.pack("<I", stage))
    cpu.mem_write(entity + 0x330, struct.pack("<I", definition))
    # The entity's owner is distinct. The point-character corner bonus
    # therefore does not enter this comparison of spawned entities.
    cpu.mem_write(entity + 0x2D4, struct.pack("<I", entity + 0x3000))

    def native(facing, x, y, box, limits):
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_ESP, stack - 0x400)
        cpu.reg_write(UC_X86_REG_ESI, entity)
        cpu.mem_write(entity + 0xE0, struct.pack("<f", 1 if facing else -1))
        cpu.mem_write(entity + 0x2FC, struct.pack("<ii", x, y))
        cpu.mem_write(definition + 0x360, struct.pack("<4i", *box))
        cpu.mem_write(camera + 0x25C, struct.pack("<4i", *limits))
        cpu.mem_write(entity + 0x34, struct.pack("<ff", 99, 99))
        # FUN_0049a7f0 from the definition box load through slots 0d and 0e.
        cpu.emu_start(0x49BC5C, 0x49BF24, count=160)
        if cpu.reg_read(UC_X86_REG_EIP) != 0x49BF24:
            raise RuntimeError("The original boundary block did not reach its end")
        return struct.unpack("<ff", cpu.mem_read(entity + 0x34, 8))

    def native_motion(facing, mode, x4, dx4, box, left, right, width):
        # The ground flag stays clear to isolate horizontal clipping. The
        # native routine reads both the floating point and integer origins.
        done = stack + 0x8000
        cpu.mem_write(stage + 0x10, struct.pack("<i", width))
        cpu.mem_write(camera + 0x264, struct.pack("<ii", left, right))
        cpu.mem_write(definition + 0x360, struct.pack("<4i", *box))
        cpu.mem_write(entity + 0xE0, struct.pack("<f", 1 if facing else -1))
        cpu.mem_write(entity + 0x4C, struct.pack("<f", 0))
        cpu.mem_write(entity + 0x288, struct.pack("<ff", 0, mode))
        cpu.mem_write(entity + 0x2F4, struct.pack("<ffii", x4 / 4, 0, int(x4 / 4), 0))
        cpu.mem_write(stack, struct.pack("<Iff", done, dx4 / 4, 0))
        cpu.reg_write(UC_X86_REG_ECX, entity)
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.emu_start(0x49C840, done, count=300)
        if cpu.reg_read(UC_X86_REG_EIP) != done:
            raise RuntimeError("The original movement routine did not return")
        return tuple(4 * struct.unpack("<f", cpu.mem_read(entity + offset, 4))[0]
                     for offset in (0x2F4, 0x4C))

    def native_contact(same, source_flags, target_flags):
        target, done = entity + 0x3000, stack + 0x8000
        cpu.mem_write(entity + 0x64, struct.pack("<f", 1))
        cpu.mem_write(target + 0x64, struct.pack("<f", 1 if same else 2))
        cpu.mem_write(entity + 0x23C, struct.pack("<f", source_flags))
        cpu.mem_write(target + 0x23C, struct.pack("<f", target_flags))
        cpu.mem_write(stack, struct.pack("<II", done, target))
        cpu.reg_write(UC_X86_REG_ECX, entity)
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.emu_start(0x49E400, done, count=60)
        if cpu.reg_read(UC_X86_REG_EIP) != done:
            raise RuntimeError("The contact eligibility routine did not return")
        return cpu.reg_read(UC_X86_REG_EAX) & 255

    def native_protection(shot, mask, attack):
        # FUN_0049e470 has already found overlapping boxes. Compare the
        # ordinary class and projectile gates before category exceptions.
        target = entity + 0x3000
        cpu.mem_write(stack - 0x10, struct.pack("<I", entity))
        cpu.mem_write(stack + 8, struct.pack("<I", target))
        cpu.mem_write(stack - 0x50, struct.pack("<I", attack))
        cpu.mem_write(entity + 0x240, struct.pack("<f", shot))
        cpu.mem_write(target + 0xF4, struct.pack("<f", mask))
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_ESP, stack - 0x400)
        cpu.emu_start(0x49ECBF, 0x49ED08, count=100)
        if cpu.reg_read(UC_X86_REG_EIP) != 0x49ED08:
            raise RuntimeError("Protection test did not finish")
        return cpu.mem_read(stack - 0x11, 1)[0]

    result = subprocess.run([str(args.runner.resolve()), str(args.data.resolve()), "--projectile-bounds"],
                            text=True, capture_output=True, check=True, timeout=240)
    counts = Counter()
    motion_counts = Counter()
    children = set()
    contacts = set()
    protection = set()
    mismatches = 0
    failures = []
    for line in result.stdout.splitlines():
        name, child, *fields = line.split()
        values = list(map(int, fields))
        if name == "motion":
            expected = native_motion(*values[:4], values[4:8], *values[8:11])
            actual = tuple(values[11:])
            motion_counts[child] += 1
        elif name == "contact":
            source, target, actual = values
            expected = native_contact(int(child), source, target)
            contacts.add((child, source, target))
        elif name == "protection":
            mask, attack, actual = values
            expected = native_protection(int(child), mask, attack)
            protection.add((child, mask, attack))
        else:
            facing, x, y = values[:3]
            expected = native(facing, x, y, values[3:7], values[7:11])
            actual = tuple(values[11:])
            counts[name] += 1
            children.add((name, child))
        if expected != actual:
            mismatches += 1
            if len(failures) < 10:
                failures.append(dict(case=line, original=expected, runtime=actual))
    if len(counts) != 18 or sum(counts.values()) != 48 * len(children) or len(contacts) != 512:
        raise RuntimeError("Incomplete roster or missing boundary samples")
    if motion_counts != Counter({name: 480 for name in counts}):
        raise RuntimeError("Incomplete character motion samples")
    if len(protection) != 3 * 256 * 256:
        raise RuntimeError("Incomplete protection samples")
    report = dict(sha256=VERIFIED, cases=sum(counts.values()), entities=len(children),
                  motion_cases=sum(motion_counts.values()),
                  protection_cases=len(protection),
                  contact_cases=len(contacts), per_fighter=counts, mismatches=mismatches, examples=failures)
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    return int(mismatches != 0)


if __name__ == "__main__":
    sys.exit(main())
