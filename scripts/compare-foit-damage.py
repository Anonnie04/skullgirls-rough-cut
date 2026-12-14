"""Compare FUN_0049dd80 damage arithmetic with the pinned Windows executable.

Category queries are supplied from the case's category masks. The original
scaling, minimum, capture, undizzy, sign and integer-conversion code executes.
The optional combo pass runs the counted reaction record and can compare
the resulting damage against a Super Laser trace. Category predicates are
supplied from the move data, without the dynamic category registry.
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
    parser.add_argument("--combo", action="store_true")
    parser.add_argument("--beam-trace", type=Path)
    parser.add_argument("--armor-trace", type=Path)
    parser.add_argument("--trades-trace", type=Path)
    parser.add_argument("--owners-trace", type=Path)
    parser.add_argument("--team-counters-trace", type=Path)
    parser.add_argument("--bubble-return-trace", type=Path)
    parser.add_argument("--return-commands-trace", type=Path)
    parser.add_argument("--barrel-trace", type=Path)
    parser.add_argument("--dump", type=Path)
    parser.add_argument("--data", type=Path)
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_ECX,
        UC_X86_REG_ESP, UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_EBP,
        UC_X86_REG_XMM2, UC_X86_REG_XMM3, UC_X86_REG_MXCSR)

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
    word(0xc5f054, name_hash("NoComboHit"))
    category_flags[name_hash("NoComboHit")] = 32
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
    # FUN_0044e300 copies bit 2 of the third serialized frame byte to
    # bit 4 of frame+1c. FUN_0049a7f0 increments the victim's count and
    # updates the scale before running the pending incoming hit script.
    frame, bp = 0x2008000, stack - 0x1000

    def advance(count, scale, flags, excluded):
        word(victim + 0x36c, count)
        word(victim + 0x14c, scale)
        word(victim + 0x2e0, attacker)
        word(victim + 0x384, 0)
        masks[attacker] = 32 if excluded else 0
        word(frame + 0x1c, (flags >> 14) & 16)
        word(bp - 0x2dc, frame)
        machine.reg_write(UC_X86_REG_EBP, bp)
        machine.reg_write(UC_X86_REG_ESP, bp - 0x500)
        machine.reg_write(UC_X86_REG_ESI, victim)
        machine.reg_write(UC_X86_REG_XMM2, read(0x807b10))
        machine.reg_write(UC_X86_REG_XMM3, bits(.2))
        machine.emu_start(0x49ad31, 0x49ad9d, count=250)
        if machine.reg_read(UC_X86_REG_EIP) != 0x49ad9d:
            raise RuntimeError("Original combo record did not finish")
        return read(victim + 0x36c), read(victim + 0x14c)

    updates = []
    if args.combo:
        updates = [(count, bits(scale), flags, excluded)
                   for count in range(65) for scale in (0, .1, .2, .21, .25, .45, .55, .6, 1, 1.2)
                   for flags in (0, 0x80000a, 0x84001a, 0x40000, 0xa0001a)
                   for excluded in (0, 1)]
        output = subprocess.run([str(args.runner.resolve()), "--combo"],
            input="".join(" ".join(map(str, row)) + "\n" for row in updates),
            text=True, capture_output=True, check=True, timeout=90).stdout.splitlines()
        if len(output) != len(updates):
            raise RuntimeError("Incomplete combo record results")
        for row, line in zip(updates, output):
            original, actual = advance(*row), tuple(map(int, line.split()))
            if original != actual:
                mismatches.append({"record": row, "native": original, "reconstruction": actual})

    def combo_amounts(sequence, tags):
        # Use the observed number of hits. Each amount is settled by
        # FUN_0049dd80 before the next reaction record advances the scale.
        machine.mem_write(victim, bytes(0x800))
        machine.mem_write(attacker, bytes(0x800))
        word(victim + 0x2d4, victim)
        word(victim + 0x2e8, defaults)
        word(victim + 0x64, bits(1))
        word(victim + 0x6c, bits(1))
        word(defaults + 0x98, bits(240))
        word(attacker + 0x378, descriptor)
        mask = sum(value for key, value in category_flags.items() if key in tags)
        amounts, hits, scale = [], 0, bits(1)
        for hit in sequence:
            word(descriptor + 4, bits(hit["minimum_scaling"]))
            masks[victim], masks[attacker] = 0, mask
            word(victim + 0x14c, scale)
            machine.mem_write(stack, struct.pack("<III", stop, hit["damage"], attacker))
            machine.reg_write(UC_X86_REG_ECX, victim)
            machine.reg_write(UC_X86_REG_ESP, stack)
            machine.emu_start(0x49dd80, stop, count=10000)
            if machine.reg_read(UC_X86_REG_EIP) != stop:
                raise RuntimeError("Original beam damage routine did not return")
            amounts.append(machine.reg_read(UC_X86_REG_EAX))
            hits, scale = advance(hits, scale, 0x84001a, mask & 32)
        return amounts

    beams, totals, argus = set(), {}, []
    if args.beam_trace:
        if not args.data or not args.dump:
            parser.error("--beam-trace requires --data and --dump")
        table = json.loads(subprocess.check_output([str(args.dump.resolve()), str(args.data.resolve()),
                                                   "robofortune"], timeout=60))
        for line in args.beam_trace.read_text(encoding="utf-8-sig").splitlines():
            name, label, level, side, tier, first, count, actual, hitstop = line.split()
            key = (int(tier), int(count))
            if label != "laser" or int(level) != 1 + 2 * key[0] or key[1] <= 0:
                raise ValueError("Unexpected laser sample")
            beams.add((name, level, side))
            if key not in totals:
                move = table["children"][53]["moves"][key[0]]
                totals[key] = sum(combo_amounts([move["frames"][0]["hit"]] * key[1], move["categories"]))
            if totals[key] != int(actual):
                mismatches.append({"beam": line, "native": totals[key]})
        if len(beams) != 108:
            raise RuntimeError("Incomplete roster beam trace")
        # The Peacock regression checks each value in this separate
        # sequence before the 30 small shots are emitted.
        peacock = json.loads(subprocess.check_output([str(args.dump.resolve()), str(args.data.resolve()),
                                                     "peacock"], timeout=60))
        move = peacock["children"][49]["moves"][0]
        tick = move["tick"]["frame"]
        argus = combo_amounts([tick["variants"][0]["hit"]] * 5 + [tick["hit"]], move["categories"])
    armor, trades, owners, counters = {}, {}, {}, {}
    bubbles, returns, identifiers = {}, {}, {}
    if (args.armor_trace or args.trades_trace or args.owners_trace or args.team_counters_trace
            or args.bubble_return_trace or args.return_commands_trace or args.barrel_trace):
        from functools import lru_cache
        from original_armor import compare_armor
        from original_floor import OriginalFloor
        if not args.data or not args.dump:
            parser.error("Armor, trade, owner and counter checks require --data and --dump")

        @lru_cache(None)
        def load(name):
            return json.loads(subprocess.check_output([str(args.dump.resolve()), str(args.data.resolve()),
                                                       name], timeout=60))

        # Armor uses the actual override predicates and assignments. Isolate
        # them from the category hook used by the scaling-only checks.
        scene = Uc(UC_ARCH_X86, UC_MODE_32)
        scene.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
        scene.mem_write(base, pe.get_memory_mapped_image())
        scene.mem_map(0x2000000, 0x40000)
        scene.reg_write(UC_X86_REG_MXCSR, 0x1f80)
        if args.armor_trace:
            armor = compare_armor(OriginalFloor(scene, victim, stack), args.armor_trace, load, mismatches)
        if args.trades_trace:
            from original_trades import compare_trades
            trades = compare_trades(OriginalFloor(scene, victim, stack), args.trades_trace, load, mismatches)
        if args.team_counters_trace:
            from original_counters import compare_counters
            counters = compare_counters(OriginalFloor(scene, victim, stack), args.team_counters_trace, load, mismatches)
        if args.barrel_trace:
            from original_returns import compare_identifiers
            identifiers = compare_identifiers(OriginalFloor(scene, victim, stack), args.barrel_trace, load, mismatches)
        if args.bubble_return_trace:
            from original_returns import compare_bubble_return
            bubbles = compare_bubble_return(OriginalFloor(scene, victim, stack), args.bubble_return_trace, load, mismatches)
        if args.return_commands_trace:
            from original_returns import compare_returns
            returns = compare_returns(OriginalFloor(scene, victim, stack), args.return_commands_trace, load, mismatches)
        if args.owners_trace:
            from original_owners import compare_owners
            owners = compare_owners(OriginalFloor(scene, victim, stack), args.owners_trace, load, mismatches)
    report = {"executable_sha256": digest, "cases": len(cases), "mismatch_count": len(mismatches),
        "combo_updates": len(updates), "beams": len(beams), "armor": armor, "super_trades": trades,
        "projectile_owners": owners, "projectile_counters": counters,
        "bubble_return": bubbles, "return_commands": returns, "identifiers": identifiers,
        "beam_damage": {str(k): v for k, v in totals.items()}, "argus_expected": argus,
        "mismatches": mismatches[:20], "category_names": list(CATEGORIES.values()),
        "scope": "FUN_0049dd80 with supplied category predicates. Optional 0x49ad31 combo updates and beam "
                 "totals use observed hit counts. Armor checks use supplied entry states and scaled amounts. "
                 "Retaliation uses the observed bank and charge variant. Super trades use observed "
                 "contact records and both counter flags. Owner probes check 0049a412 and the flag scripts "
                 "with observed handoff states. Projectile counters use the measured attack age at contact. "
                 "Return commands check the original flag operations at the observed handoffs. Excludes live matches."}
    print(json.dumps(report, indent=2))
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return int(bool(mismatches))


if __name__ == "__main__":
    raise SystemExit(main())
