"""Check uncaptured point-vs-point push corrections against FUN_0049d2b0."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys


VERIFIED = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def separate(cpu, stack, entity, inputs):
    from unicorn.x86_const import (UC_X86_REG_ECX, UC_X86_REG_EDX,
                                   UC_X86_REG_ESP, UC_X86_REG_EIP)
    done = stack + 0x8000
    cpu.mem_write(0xC5EE6C, bytes(8))
    for side, address in enumerate((entity, entity+0x1000)):
        fields = inputs[2+side*12:14+side*12]
        old, old_y, top, bottom, left, right, x, y, above, below, lo, hi = fields
        cpu.mem_write(address, bytes(0x400))
        cpu.mem_write(address+0x6c, struct.pack("<f", 1))
        cpu.mem_write(address+0xd0, struct.pack("<f", inputs[side]))
        cpu.mem_write(address+0xe0, struct.pack("<f", 1))
        cpu.mem_write(address+0x290, struct.pack("<2f", 1, 1))
        cpu.mem_write(address+0x2fc, struct.pack("<2i", x, y))
        cpu.mem_write(address+0x30c, struct.pack("<7i", old, old_y, top-old_y, bottom-old_y, left-old, right-old, 1))
        cpu.mem_write(address+0x364, b"\x01")
        cpu.mem_write(address+0x3c4, struct.pack("<4i", y-above, y-below, lo-x, hi-x))
    cpu.mem_write(stack, struct.pack("<I", done))
    cpu.reg_write(UC_X86_REG_ECX,entity)
    cpu.reg_write(UC_X86_REG_EDX,entity+0x1000)
    cpu.reg_write(UC_X86_REG_ESP,stack)
    cpu.emu_start(0x49D2B0, done, count=500000)
    if cpu.reg_read(UC_X86_REG_EIP) != done:
        raise RuntimeError("Native push routine did not return")
    return [struct.unpack("<f",cpu.mem_read(address+0x328,4))[0] for address in (entity,entity+0x1000)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("exe", "runner", "data", "module-dir", "report"):
        parser.add_argument("--" + option, type=Path, required=option in ("exe", "runner", "data"))
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_EIP, UC_X86_REG_MXCSR

    image = args.exe.read_bytes()
    if hashlib.sha256(image).hexdigest() != VERIFIED:
        parser.error("The executable differs from the verified comparison build")
    pe = pefile.PE(data=image)
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    base = pe.OPTIONAL_HEADER.ImageBase
    cpu.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
    cpu.mem_write(base, pe.get_memory_mapped_image())
    entity, stack = 0x2000000, 0x2010000
    cpu.mem_map(entity, 0x20000)
    cpu.reg_write(UC_X86_REG_MXCSR, 0x1F80)

    # The routine looks up a category hash even when neither actor is
    # captured. Neither branch uses the result here. Skip that CRT call
    # so the isolated fixture has no dependency on the game's string table.
    def unused_category(machine, address, size, _data):
        machine.reg_write(UC_X86_REG_EAX, 0)
        machine.reg_write(UC_X86_REG_EIP, address + size)

    cpu.hook_add(UC_HOOK_CODE, unused_category, begin=0x49D84C, end=0x49D84C)
    result = subprocess.run([str(args.runner.resolve()), str(args.data.resolve()), "--push-boxes"],
                            text=True, capture_output=True, check=True, timeout=240)
    counts = Counter()
    failures = []
    mismatches = 0
    for line in result.stdout.splitlines():
        name, *fields = line.split()
        values = list(map(int, fields))
        if len(values) != 28:
            raise RuntimeError("Malformed push sample")
        original = separate(cpu, stack, entity, values[:-2])
        counts[name] += 1
        if original != values[-2:]:
            mismatches += 1
            if len(failures) < 8:
                failures.append(dict(case=line, original=original, runtime=values[-2:]))
    if len(counts) != 18 or set(counts.values()) != {288}:
        raise RuntimeError("Incomplete body push samples")
    report = dict(sha256=VERIFIED, cases=sum(counts.values()), mismatches=mismatches,
                  per_fighter=counts, examples=failures)
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    return int(mismatches != 0)


if __name__ == "__main__":
    sys.exit(main())
