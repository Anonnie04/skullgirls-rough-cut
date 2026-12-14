"""Compare runtime box transforms and edge decisions with the supplied game."""

import argparse
import collections
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

from original_floor import OriginalFloor
from original_revivals import compare_revivals


VERIFIED = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--module-dir", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--revivals-trace", type=Path)
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EIP,
                                    UC_X86_REG_ESP, UC_X86_REG_MXCSR)

    image = args.exe.read_bytes()
    digest = hashlib.sha256(image).hexdigest()
    if digest != VERIFIED:
        parser.error("The executable differs from the verified comparison build")
    pe = pefile.PE(data=image)
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    base = pe.OPTIONAL_HEADER.ImageBase
    cpu.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
    cpu.mem_write(base, pe.get_memory_mapped_image())
    entity, output, stack, done = 0x2000000, 0x2001000, 0x2010000, 0x201F000
    cpu.mem_map(entity, 0x20000)
    cpu.reg_write(UC_X86_REG_MXCSR, 0x1F80)

    def stop_on_rejection(machine, address, size, context):
        machine.emu_stop()

    cpu.hook_add(UC_HOOK_CODE, stop_on_rejection, begin=0x49EB78, end=0x49EB78)

    def transform(box, x, y, facing, sx, sy):
        cpu.mem_write(entity + 0x2FC, struct.pack("<ii", x, y))
        cpu.mem_write(entity + 0x290, struct.pack("<ff", sx, sy))
        cpu.mem_write(entity + 0xE0, struct.pack("<f", 1 if facing else -1))
        cpu.mem_write(stack, struct.pack("<II4i", done, output, *box))
        cpu.reg_write(UC_X86_REG_ECX, entity)
        cpu.reg_write(UC_X86_REG_ESP, stack)
        # This also calls FUN_004a1280, including its float-to-int truncation.
        cpu.emu_start(0x49E350, done, count=500)
        if cpu.reg_read(UC_X86_REG_EIP) != done:
            raise RuntimeError("World-box transform did not return")
        return struct.unpack("<4i", cpu.mem_read(output, 16))

    def overlap(attack, victim):
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.mem_write(stack - 0x10C, struct.pack("<4i", *attack))
        cpu.mem_write(stack - 0xC8, struct.pack("<4i", *victim))
        cpu.emu_start(0x49E9ED, 0x49EA35, count=20)
        end = cpu.reg_read(UC_X86_REG_EIP)
        if end not in (0x49EA35, 0x49EB78):
            raise RuntimeError("Native overlap block did not reach a decision")
        return int(end == 0x49EA35)

    result = subprocess.run([str(args.runner.resolve()), str(args.data.resolve()), "--combat-boxes"],
                            text=True, capture_output=True, check=True, timeout=240)
    counts = collections.Counter()
    decisions = 0
    groups = collections.Counter()
    failures = []
    for line in result.stdout.splitlines():
        name, group, x, y, facing, sx, sy, *values = line.split()
        values = tuple(map(int, values))
        if len(values) != 16:
            raise ValueError("Incomplete box comparison record")
        world = transform(values[:4], int(x), int(y), int(facing), float(sx), float(sy))
        top, bottom, left, right = world
        expected = tuple(overlap(world, target) for gap in (0, 1) for target in (
            (bottom+8, bottom, right+gap, right+gap+8),
            (bottom+8, bottom, left-gap-8, left-gap),
            (top+gap+8, top+gap, left, left+8),
            (bottom-gap, bottom-gap-8, left, left+8),
        ))
        decisions += len(expected)
        if values[4:] != world + expected:
            failures.append({"sample": line, "original": world + expected})
        counts[name] += 1
        groups[group] += 1
    if len(counts) != 18 or len(groups) != 3:
        raise RuntimeError("Expected all 18 fighters and three box groups")
    # Pre-contact poses from the mirrored, off-center super trials. Compare
    # every attack/hurt pair, including the exact touch and the one-unit gap.
    supers = subprocess.run([str(args.runner.resolve()), str(args.data.resolve()), "--super-edges"],
                            text=True, capture_output=True, check=True, timeout=120)
    super_checks = 0
    for line in supers.stdout.splitlines():
        _, _, x, y, facing, tx, ty, target_facing, *values = map(int, line.split())
        attack = transform(values[:4], x, y, facing, 1, 1)
        victim = transform(values[4:8], tx, ty, target_facing, 1, 1)
        expected = overlap(attack, victim)
        if values[8] != expected:
            failures.append({"sample": line, "original": expected})
        super_checks += 1
    if super_checks != 312:
        raise RuntimeError("Missing super contact pairs")
    revivals = {}
    if args.revivals_trace:
        dump = args.dump or args.runner.with_name("skullgirls-foit-dump" + args.runner.suffix)

        def load(name):
            return json.loads(subprocess.check_output([str(dump), str(args.data), name], timeout=60))

        native = OriginalFloor(cpu, entity, done, 64)
        revivals = compare_revivals(native, args.revivals_trace, counts.keys(), load, transform, overlap, failures)
    samples = sum(counts.values())
    report = {"executable_sha256": digest, "transforms": samples, "overlap_checks": decisions,
              "super_overlap_checks": super_checks, "revivals": revivals,
              "fighters": counts, "groups": groups, "mismatch_count": len(failures),
              "examples": failures[:10],
              "scope": "Every 29th attack, hurt and push box from each character. Both facings, "
                       "three scales, touching and one-unit separation on all four edges. AED uses both "
                       "command branches and the two recorded reserve positions. Excludes general frame selection, "
                       "invulnerability and collision order."}
    print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
