"""Verify silent sound-event forwarding against the original Windows function."""
import argparse
import hashlib
import json
from pathlib import Path
import random
import struct
import sys

EXPECTED_SHA256 = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--module-dir", type=Path)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_EIP, UC_X86_REG_EAX

    raw = args.exe.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != EXPECTED_SHA256:
        parser.error("Executable SHA-256 differs from the verified build")
    pe = pefile.PE(data=raw)
    emulator = Uc(UC_ARCH_X86, UC_MODE_32)
    base = pe.OPTIONAL_HEADER.ImageBase
    emulator.mem_map(0, 0x1000)  # The function's SEH chain uses fs:[0].
    emulator.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
    emulator.mem_write(base, pe.get_memory_mapped_image())
    emulator.mem_map(0x2000000, 0x30000)
    emulator.mem_write(0xC5EBFB, b"\x01")
    emulator.mem_write(0xC5EF2C, struct.pack("<I", 1))
    stop, choice, metadata, output, stack = 0x2000000, 0x2001000, 0x2002000, 0x2003000, 0x202F000
    # Native choice +0x0c points to child/forwarding metadata. Five literal
    # destination operands start at metadata +0x0c. Mode is choice +0x14.
    emulator.mem_write(choice + 12, struct.pack("<I", metadata))
    emulator.mem_write(choice + 20, struct.pack("<I", 3))
    random_values = random.Random(0x481710)
    cases = [[0] * 5, [42, 43, 44, 45, 46], [0xFFFFFFFF, 0, 1, 0x80000000, 0x1505]]
    cases.extend([[random_values.getrandbits(32) for _ in range(5)] for _ in range(256)])
    for expected in cases:
        emulator.mem_write(output, bytes(64))
        for index, event in enumerate(expected):
            emulator.mem_write(metadata + 12 + index * 8, struct.pack("<II", event, 0))
        emulator.mem_write(stack, struct.pack("<IIIII", stop, choice, output, 1, 0))
        emulator.reg_write(UC_X86_REG_ESP, stack)
        # Execute the actual routine, including operand resolution and its
        # silent return. No audio or math entry points are replaced by hooks.
        emulator.emu_start(0x481710, stop, count=10000)
        actual = list(struct.unpack("<5I", emulator.mem_read(output + 0x2C, 20)))
        if emulator.reg_read(UC_X86_REG_EIP) != stop or (emulator.reg_read(UC_X86_REG_EAX) & 255) != 0 or actual != expected:
            raise RuntimeError(f"Native silent-forwarding mismatch: {expected} -> {actual}")
    report = {"executable_sha256": digest, "function": "00481710", "mode": 3,
              "cases": len(cases), "destinations_per_case": 5, "native_playback_flag": False, "passed": True}
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
