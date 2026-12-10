"""Compare FUN_0049dd80 damage arithmetic with the pinned Windows executable.

Category queries are supplied from the case's category masks. The original
scaling, minimum, capture, undizzy, sign and integer-conversion code executes.
This does not emulate the engine's dynamic category registry or combo clock.
"""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct
import subprocess
import sys

SHA256 = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"
CATEGORIES = {0xc5eff8: "RespectMinScalingAtMaxUndizzy", 0xc5f030: "Lv3",
    0xc5f078: "Lv3IfFlag25", 0xc5eff0: "Lv5", 0xc5f004: "Lv5IfFlag25"}


def bits(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]


def name_hash(name):
    result = 0x1505
    for ch in name.upper().encode("ascii"):
        result = (result * 33 ^ ch) & 0xffffffff
    return result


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
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_ECX,
        UC_X86_REG_ESP, UC_X86_REG_EIP, UC_X86_REG_XMM2, UC_X86_REG_MXCSR)

    raw = args.exe.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SHA256:
        parser.error("Original executable SHA-256 differs from the verified build")
    pe = pefile.PE(data=raw)
    machine = Uc(UC_ARCH_X86, UC_MODE_32)
    base = pe.OPTIONAL_HEADER.ImageBase
    machine.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
    machine.mem_write(base, pe.get_memory_mapped_image())
    machine.mem_map(0x2000000, 0x40000)
    victim, attacker, defaults, descriptor = 0x2000000, 0x2001000, 0x2002000, 0x2003000
    game, stack, stop = 0x2004000, 0x203f000, 0x203e000

    def word(address, value):
        machine.mem_write(address, struct.pack("<I", value))

    def read(address):
        return struct.unpack("<I", machine.mem_read(address, 4))[0]

    word(0xc5ea4c, game)
    word(game + 0x174, 7)  # Publish scaling without the replay/mode callbacks.
    masks = {}
    category_flags = {}
    for i, (address, name) in enumerate(CATEGORIES.items()):
        value = name_hash(name)
        word(address, value)
        category_flags[value] = 1 << i
    native_scaling = [bits(1)]

    def hook(uc, address, _size, _context):
        if address == 0x69dc70:
            sp = uc.reg_read(UC_X86_REG_ESP)
            key, entity = read(sp + 4), read(sp + 8)
            uc.reg_write(UC_X86_REG_EAX, int(bool(masks.get(entity, 0) & category_flags.get(key, 0))))
            uc.reg_write(UC_X86_REG_ESP, sp + 12)
            uc.reg_write(UC_X86_REG_EIP, read(sp))
        elif address == 0x49dfe1:
            native_scaling[0] = uc.reg_read(UC_X86_REG_XMM2) & 0xffffffff

    machine.hook_add(UC_HOOK_CODE, hook)
    rng = random.Random(0x49DD80)
    cases = []
    for damage in (-2147483648, -2147483647, -2000, -1000, -999, -1, 0, 1, 999, 1000, 2000, 65535, 2147483647):
        for scaling in (0, 0.1, 0.2, 0.2749999, 0.45, 0.75, 1, 1.2):
            for flags in (0, 1, 2, 3, 7, 11, 19, 31):
                for categories in (0, 1, 2, 4, 8, 16, 31):
                    values = [scaling, rng.choice([0, 0.7, 1, 1.01, -1]),
                        rng.choice([0, 239, 240, 320]), rng.choice([0, 240]),
                        rng.choice([0, 1, 2]), rng.choice([0, 1, 2]),
                        rng.choice([0, 3]), rng.choice([0, -0.9, -1, -1.1])]
                    cases.append([damage, *map(bits, values), flags, categories, rng.randrange(32)])
    for _ in range(5000):
        values = [rng.uniform(-0.5, 1.5), rng.uniform(-0.5, 1.5), rng.uniform(0, 320),
            rng.choice([0, 240]), rng.choice([0, 1, 2]), rng.choice([0, 1, 2]),
            rng.choice([0, 1]), rng.uniform(-1.2, 0.2)]
        cases.append([rng.randint(-100000, 100000), *map(bits, values),
            rng.randrange(32), rng.randrange(32), rng.randrange(32)])
    output = subprocess.run([str(args.runner.resolve()), "--evaluate"],
        input="".join(" ".join(map(str, row)) + "\n" for row in cases),
        text=True, capture_output=True, check=True, timeout=120).stdout.splitlines()
    if len(output) != len(cases):
        raise RuntimeError("Runner returned the wrong damage result count")
    mismatches = []
    for row, line in zip(cases, output):
        damage, scaling, minimum, undizzy, limit, point, state16, state83, capture_minimum, flags, ac, vc = row
        for entity in (victim, attacker):
            machine.mem_write(entity, bytes(0x800))
        for offset, value in ((0x14c, scaling), (0x98, undizzy), (0x6c, point),
                              (0x58, state16), (0x20c, state83)):
            word(victim + offset, value)
        word(victim + 0x2d4, victim if flags & 1 else attacker)
        word(victim + 0x2e8, defaults)
        word(victim + 0x64, bits(1))
        word(defaults + 0x98, limit)
        word(attacker + 0x378, descriptor)
        word(descriptor + 4, minimum)
        word(attacker + 0x1e0, capture_minimum)
        word(attacker + 0x3e8, attacker if flags & 8 else 0)
        word(attacker + 0x2c4, (1 << 25) if flags & 16 else 0)
        if flags & 4:
            word(victim + 0x28, bits(1))
            word(victim + 0x334, attacker)
            word(attacker + 0x338, victim)
        masks[victim], masks[attacker] = vc, ac
        machine.mem_write(stack, struct.pack("<III", stop, damage & 0xffffffff, attacker if flags & 2 else 0))
        machine.reg_write(UC_X86_REG_ECX, victim)
        machine.reg_write(UC_X86_REG_ESP, stack)
        machine.reg_write(UC_X86_REG_MXCSR, 0x1f80)
        native_scaling[0] = bits(1)
        machine.emu_start(0x49dd80, stop, count=10000)
        if machine.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError("Original damage routine did not return")
        amount = struct.unpack("<i", struct.pack("<I", machine.reg_read(UC_X86_REG_EAX)))[0]
        native = [amount, native_scaling[0]]
        actual = list(map(int, line.split()))
        if native != actual:
            mismatches.append({"case": row, "native": native, "reconstruction": actual})
    report = {"executable_sha256": digest, "cases": len(cases), "mismatch_count": len(mismatches),
        "mismatches": mismatches[:20], "category_names": list(CATEGORIES.values()),
        "scope": "FUN_0049dd80 arithmetic with supplied category predicates; excludes dynamic category registry, combo clock, later team multipliers and full-match parity."}
    print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(bool(mismatches))


if __name__ == "__main__":
    raise SystemExit(main())
