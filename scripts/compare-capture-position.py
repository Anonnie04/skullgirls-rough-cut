"""Compare the original capture attachment geometry with the reconstruction.

Runs FUN_004978c0 until it submits the victim displacement. Pose selection and
stage clipping are stubbed; the frame lookup, named-point lookup, rotation,
scale, facing and integer conversions execute from the pinned executable.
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


def name_hash(name):
    value = 0x1505
    for ch in name.upper().encode("ascii"):
        value = (value * 33 ^ ch) & 0xffffffff
    return value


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
    from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_FPCW, UC_X86_REG_MXCSR

    data = args.exe.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        parser.error("Executable SHA-256 differs from the verified build")
    pe = pefile.PE(data=data)
    emulator = Uc(UC_ARCH_X86, UC_MODE_32)
    base = pe.OPTIONAL_HEADER.ImageBase
    emulator.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
    emulator.mem_write(base, pe.get_memory_mapped_image())
    emulator.mem_map(0, 0x1000)
    emulator.mem_map(0x2000000, 0x40000)
    emulator.mem_map(0x2100000, 0x40000)
    attacker, victim = 0x2100000, 0x2101000
    stack, stop = 0x203f000, 0x213f000

    def u32(address, value):
        emulator.mem_write(address, struct.pack("<I", value))

    def f32(address, value):
        emulator.mem_write(address, struct.pack("<f", value))

    u32(0x2c, 0x2130000)
    u32(0x2130000, 0x2131000)
    u32(0x2131004, 0x7fffffff)
    names = ("Head", "Shoulder", "Hips", "Knees", "Feet", "Victim")
    for address, name in zip((0xc6dea4, 0xc6ded8, 0xc6decc, 0xc6dec0, 0xc6ded0, 0xc6dec4), names):
        u32(address, name_hash(name))

    def hook(machine, address, _size, _context):
        if address == 0x49c7b0:
            machine.emu_stop()
        elif address in (0x44df20, 0x4a1390):
            sp = machine.reg_read(UC_X86_REG_ESP)
            ret = struct.unpack("<I", machine.mem_read(sp, 4))[0]
            machine.reg_write(UC_X86_REG_ESP, sp + (12 if address == 0x44df20 else 8))
            machine.reg_write(UC_X86_REG_EIP, ret)

    emulator.hook_add(UC_HOOK_CODE, hook)
    rng = random.Random(0x4978C0)
    cases = []
    for facing in (1, -1):
        for victim_facing in (1, -1):
            for selector in range(7):
                for angle in (0, 30, -45, 90, 135, 180, 270, rng.uniform(-360, 360)):
                    for scale in (0.5, 1, 1.5):
                        cases.append([facing, victim_facing, selector, angle, scale, 2 - scale,
                            rng.uniform(-200, 200), rng.uniform(-200, 200), 700, 300,
                            *[rng.randint(-250, 250) for _ in range(12)]])
    result = subprocess.run([str(args.runner.resolve()), "--position"], text=True,
        input="".join(" ".join(format(value, ".17g") for value in case) + "\n" for case in cases),
        capture_output=True, check=True, timeout=120)
    results = [list(map(int, line.split())) for line in result.stdout.splitlines()]
    if len(results) != len(cases):
        raise RuntimeError("Runner returned the wrong attachment result count")
    mismatches = []
    for case, actual in zip(cases, results):
        af, vf, selector, angle, sx, sy, dx, dy, x, y, *geometry = case
        for entity, offset in ((attacker, 0), (victim, 0x10000)):
            emulator.mem_write(entity, bytes(0x500))
            move, definition, frames, frame, sprite, points = [0x2102000 + offset + n for n in (0, 0x100, 0x200, 0x300, 0x400, 0x800)]
            u32(entity + 0x2ec, move)
            u32(move + 0x10, definition)
            u32(definition, frames)
            emulator.mem_write(definition + 0xc, struct.pack("<H", 1))
            u32(frames, frame)
            u32(frame + 4, sprite)
            emulator.mem_write(sprite, bytes(0x100))
            if entity == attacker:
                ox, oy, lx, ly, px, py = geometry[:6]
                entries = [(name_hash("Victim"), px, py)]
            else:
                ox, oy, lx, ly, px, py = geometry[6:]
                entries = [(name_hash(name), px + i * 3, py - i * 2) for i, name in enumerate(names)]
            emulator.mem_write(sprite, struct.pack("<ii", ox, oy))
            emulator.mem_write(sprite + 0x10, struct.pack("<ii", lx, ly))
            emulator.mem_write(points, b"".join(struct.pack("<Iii", *entry) for entry in entries))
            u32(sprite + 0x5c, points)
            u32(sprite + 0x60, points + len(entries) * 12)
        u32(attacker + 0x338, victim)
        u32(victim + 0x334, attacker)
        for slot, value in ((0x38, af), (0x6f, 1), (0x70, dx), (0x71, dy), (0x72, selector)):
            f32(attacker + slot * 4, value)
        for slot, value in ((0x38, vf), (0x7a, angle), (0xa4, sx), (0xa5, sy)):
            f32(victim + slot * 4, value)
        emulator.mem_write(attacker + 0x2fc, struct.pack("<ii", x, y))
        emulator.mem_write(stack, struct.pack("<II", stop, 1))
        emulator.reg_write(UC_X86_REG_ESP, stack)
        emulator.reg_write(UC_X86_REG_ECX, attacker)
        emulator.reg_write(UC_X86_REG_FPCW, 0x37f)
        emulator.reg_write(UC_X86_REG_MXCSR, 0x1f80)
        emulator.emu_start(0x4978c0, stop, count=100000)
        if emulator.reg_read(UC_X86_REG_EIP) != 0x49c7b0:
            raise RuntimeError("Native attachment did not submit a victim displacement")
        native = list(struct.unpack("<II", emulator.mem_read(victim + 0x328, 8)))
        if native != actual:
            mismatches.append({"case": case, "native": native, "reconstruction": actual})
    report = {"executable_sha256": digest, "cases": len(cases), "mismatch_count": len(mismatches),
        "mismatches": mismatches[:20], "scope": "Original attachment geometry with fixed supplied sprite frames; excludes pose selection, stage clipping, damage and full-match parity."}
    print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(bool(mismatches))


if __name__ == "__main__":
    raise SystemExit(main())
