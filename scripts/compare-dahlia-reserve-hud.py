"""Compare reserve ammunition texture selection with the installed original.

Runs the unmodified selection block of FUN_0063d990. Only the renderer's
texture-binding call is intercepted; actor fields, branches, division and
cache publication execute as original x86 instructions. This does not
measure rendering pixels or the surrounding HUD controller's event timing.
"""
import argparse
import hashlib
from itertools import product
import json
from pathlib import Path
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    parser.add_argument("--runner", type=Path, required=True)
    parser.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    if digest(args.exe) != ORIGINAL:
        parser.error("Original executable does not match the address-pinned image")
    sys.path.insert(0, str(args.modules))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDI,
                                  UC_X86_REG_ESI, UC_X86_REG_EBP, UC_X86_REG_ESP,
                                  UC_X86_REG_EIP, UC_X86_REG_XMM0, UC_X86_REG_MXCSR)

    image = pefile.PE(str(args.exe))
    uc = Uc(UC_ARCH_X86, UC_MODE_32)
    uc.mem_map(image.OPTIONAL_HEADER.ImageBase, (image.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
    uc.mem_write(image.OPTIONAL_HEADER.ImageBase, image.get_memory_mapped_image())
    ui, actor, frame, stack = 0x2000000, 0x2002000, 0x2006000, 0x200f000
    uc.mem_map(ui, 0x10000)
    put = lambda address, fmt, *values: uc.mem_write(address, struct.pack("<" + fmt, *values))
    get = lambda address: struct.unpack("<I", uc.mem_read(address, 4))[0]
    calls = []

    def bind(cpu, address, size, context):
        esp = cpu.reg_read(UC_X86_REG_ESP)
        calls.append([cpu.reg_read(UC_X86_REG_ECX), get(esp + 4)])
        cpu.reg_write(UC_X86_REG_EIP, get(esp))
        cpu.reg_write(UC_X86_REG_ESP, esp + 16)

    uc.hook_add(UC_HOOK_CODE, bind, begin=0x6b4da0, end=0x6b4da0)
    packed = [count * 1000000 + sum(((kind + i) % 7) * 10**i for i in range(6))
              for count, kind in product(range(7), range(7))]
    trials = list(product(range(2), (1, 2), (False, True), (False, True), packed))
    source = "".join(f"{ammo} {int(alive)} {int(dahlia)}\n"
                     for side, row, alive, dahlia, ammo in trials)
    output = subprocess.run([str(args.runner.resolve()), "--reserve-ammo"], input=source,
                            text=True, capture_output=True, check=True, timeout=30).stdout.splitlines()
    if len(output) != len(trials):
        raise ValueError("Missing host reserve ammunition selections")
    mismatches = []
    observations = []
    for case, text in zip(trials, output, strict=True):
        side, row, alive, dahlia, ammo = case
        uc.mem_write(ui, bytes(0x10000))
        for kind in range(7):
            put(ui + 0x8c4 + kind * 4, "I", 1000 + kind)
        put(ui + 0x8e0, "I", 2000)
        node = 3000 + side * 2 + row
        put(ui + (row + (side + 0x6e) * 5) * 4, "I", node)
        cache = ui + (row + side * 2 + 0x240) * 4
        put(cache, "I", 0xffffffff)
        put(actor + 0x18c, "f", float(ammo))
        put(actor + 0x100, "f", 14300.0 if alive else 0.0)
        put(frame - 0x14, "I", actor)
        put(frame - 0x18, "I", side)
        for register, value in ((UC_X86_REG_EDI, ui), (UC_X86_REG_ESI, row),
                                (UC_X86_REG_ECX, side), (UC_X86_REG_EBP, frame),
                                (UC_X86_REG_ESP, stack), (UC_X86_REG_EAX, int(dahlia)),
                                (UC_X86_REG_XMM0, 0), (UC_X86_REG_MXCSR, 0x1f80)):
            uc.reg_write(register, value)
        calls.clear()
        uc.emu_start(0x63dc6d, 0x63dd66, count=256)
        if uc.reg_read(UC_X86_REG_EIP) != 0x63dd66 or len(calls) != 1:
            raise ValueError("Incomplete original reserve selection")
        selected = get(cache)
        if calls[0] != [node, selected] or selected not in (*range(1000, 1007), 2000):
            raise ValueError("Original texture binding or cache publication changed")
        original = 7 if selected == 2000 else selected - 1000
        host = int(text)
        observations.append([*case, original, host])
        if original != host:
            mismatches.append(dict(case=case, original=original, host=host))
    report = dict(original_sha256=ORIGINAL, runner_sha256=digest(args.runner),
                  fixture_sha256=digest(Path(__file__)), original_range=["0063dc6d", "0063dd66"],
                  cases=len(trials), mismatches=len(mismatches), examples=mismatches[:8],
                  observations_sha256=hashlib.sha256(json.dumps(observations).encode()).hexdigest(),
                  scope="Reserve eye ammunition texture selection and original cache publication; rendering call intercepted")
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    return int(bool(mismatches))


if __name__ == "__main__":
    raise SystemExit(main())
