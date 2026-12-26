"""Check Big Band fixture reset positions against original initializer and camera-box code."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import roster_native


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--build", type=Path, default=ROOT / "build/roster-c63")
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--exe", type=Path, default=ROOT.parent / "steamapps/common/Skullgirls/SkullGirls.exe")
    cli.add_argument("--data", type=Path, default=ROOT / "runtime/data02")
    cli.add_argument("--modules", type=Path, default=ROOT / "output/native-compare-deps")
    args = cli.parse_args()
    roster_native.install()
    runner = roster_native.runner
    runner.init_oracle(args.exe, args.build / "skullgirls-foit-dump.exe", args.data, args.modules, True)
    n = runner.oracle.native
    from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_ECX, UC_X86_REG_XMM1
    actor, definition, box = 0x34000000, 0x34001000, 0x34002000
    n.cpu.mem_map(actor, 0x10000)
    rows = []
    layouts = [
        ("parries-right", ("parasoul", "bigband"), (700, 800)),
        ("parries-left", ("parasoul", "bigband"), (1000, 900)),
        ("manual-p1-left", ("bigband", "parasoul"), (800, 700)),
        ("manual-p1-right", ("bigband", "parasoul"), (700, 800)),
        ("manual-p2-left", ("parasoul", "bigband"), (700, 800)),
        ("manual-p2-right", ("parasoul", "bigband"), (800, 700)),
        ("commands-right", ("bigband", "parasoul"), (800, 1400)),
        ("commands-left", ("bigband", "parasoul"), (800, 200)),
        ("combat-right", ("bigband", "parasoul"), (700, 820)),
        ("combat-left", ("bigband", "parasoul"), (1000, 880)),
        ("grabs", ("bigband", "parasoul"), (700, 800)),
        ("chain-right", ("bigband", "parasoul"), (700, 800)),
        ("chain-left", ("bigband", "parasoul"), (1000, 900)),
    ]
    for label, fighters, starts in layouts:
        for side, (name, x) in enumerate(zip(fighters, starts)):
            bounds = runner.oracle.table(name).fighter["camera_bounds"]
            right = x < starts[1-side]
            n.cpu.mem_write(actor, bytes(0x4000))
            n.put(actor + 0xe0, "f", 1)
            n.put(actor + 0x330, "I", definition)
            n.put(definition + 0x2f8, "I", 0x12345678)
            n.put(definition + 0x360, "4i", *bounds)
            n.put(n.stack + 8, "III", int(not right), x, 64)
            n.cpu.reg_write(UC_X86_REG_EBP, n.stack)
            n.cpu.reg_write(UC_X86_REG_ESI, actor)
            n.cpu.reg_write(UC_X86_REG_ESP, n.stack - 0x400)
            n.cpu.reg_write(UC_X86_REG_XMM1, struct.unpack("<I", struct.pack("<f", side+1))[0])
            # Execute the initializer's actual facing, relation and origin
            # publication after its independent container cleanup call.
            n.run(0x496c4b, 0x496d47)
            get = lambda at, fmt: struct.unpack("<"+fmt, n.cpu.mem_read(at, struct.calcsize("<"+fmt)))
            world = get(actor + 0x2f4, "2f")
            integer = get(actor + 0x2fc, "2i")
            facing, = get(actor + 0xe0, "f")
            assert world == (float(x), 64.) and integer == (x, 64) and facing == (1 if right else -1)
            assert all(get(actor + offset, "I")[0] == 0 for offset in (0x338, 0x2dc, 0x334, 0x2e0))
            n.put(n.stack, "IIII", n.stop, box, x, 64)
            n.cpu.reg_write(UC_X86_REG_ESP, n.stack)
            n.cpu.reg_write(UC_X86_REG_ECX, actor)
            n.run(0x497730, n.stop)
            actual = get(box, "4i")
            lo, hi = (bounds[2], bounds[3]) if right else (-bounds[3], -bounds[2])
            expected = (64-bounds[0], 64-bounds[1], x+lo, x+hi)
            assert actual == expected, (label, side, actual, expected)
            rows.append(dict(layout=label, side=side, fighter=name, start=x, right=right,
                             origin=world, integer_origin=integer, camera_box=actual))
    report = dict(original_sha256=runner.filia.digest(args.exe),
                  initializer="00496C4B..00496D47 (after container cleanup, through facing/origin publication)",
                  camera_box="00497730", cases=len(rows), matched=len(rows),
                  source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), rows=rows)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(len(rows), "original initializer/context and camera-box checks matched")


if __name__ == "__main__":
    main()
