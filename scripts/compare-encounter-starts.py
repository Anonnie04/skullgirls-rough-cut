"""Compare live Story or challenge starts with FUN_0058a190 in the installed x86 build.

Parse the original INI values independently. The native block receives the
same fighter defaults as the host. It applies the clock, team meter, current
and recoverable life, and any increased maximum. It does not run a match.
"""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys


DIGEST = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def read_rows(path, challenges, subset=False):
    rows = {}
    raw = path.read_bytes()
    encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
    for line in raw.decode(encoding).splitlines():
        if not line.startswith("START "):
            continue
        fields = iter(line.split())
        _, actor, position, file = (next(fields) for _ in range(4))
        key = (actor, int(position))
        ticks = int(next(fields))
        teams = []
        for _ in range(2):
            meter = float(next(fields))
            size = int(next(fields))
            if not 1 <= size <= 3:
                raise ValueError(f"Invalid team size at {key}")
            members = [tuple(float(next(fields)) for _ in range(4)) for _ in range(size)]
            teams.append((meter, members))
        if list(fields) or key in rows:
            raise ValueError(f"Unexpected row at {key}")
        rows[key] = file, ticks, teams
    if challenges:
        if set(rows) != {("challenge", n) for n in range(1, 27)}:
            raise ValueError("Expected all 26 challenge starts")
    elif not subset and (len(rows) != 129 or len({actor for actor, _ in rows}) != 18):
        raise ValueError("Expected 129 unique startup rows from all 18 routes")
    if not rows:
        raise ValueError("No startup rows")
    return rows


def commands(text):
    for raw in text.splitlines():
        pair = raw.partition("#")[0].strip().split(None, 1)
        if len(pair) == 2:
            yield pair


def check_routes(archive, entries, rows, subset=False):
    """Require each route to exercise exactly its installed fight nodes, in place."""
    expected = {}
    for name, (start, size) in entries.items():
        route = Path(name)
        if (route.parent.as_posix() != "core/arcade/story" or route.suffix != ".stm"
                or "_" in route.stem):  # exclude cinematics-only and the Extras route
            continue
        archive.seek(start)
        position, fight = -1, False
        for key, value in commands(archive.read(size).decode("utf-8-sig")):
            if key == "NodeType":
                position += 1
                fight = value == "Fight"
            elif key == "FileName" and fight:
                expected[route.stem.lower(), position] = "core/" + value
    if subset:
        if any(key not in expected for key in rows):
            raise ValueError("Unknown Story route position in subset")
        expected = {key: expected[key] for key in rows}
    if expected != {key: row[0] for key, row in rows.items()}:
        raise ValueError("Startup rows do not match the installed Story routes")
    return len(set(expected.values()))


def overrides(text):
    side, seconds = 0, -1
    life, meter = [[], []], [-1, -1]
    for key, value in commands(text):
        if key == "Player":
            side = int(value) - 1
        elif key == "Fighter":
            life[side].append(-1)
        elif key == "StartingHealthByPercent":
            life[side][-1] = float(Fraction(value))
        elif key == "StartingSuper":
            meter[side] = float(value)
        elif key == "MatchLength":
            seconds = float(value)
    if not life[0]:
        life[0].append(-1)  # implicit protagonist
    return seconds, life, meter


def challenge_overrides(archive, entries, rows):
    start, size = entries["ui/config/MainMenu/challenges.ini"]
    archive.seek(start)
    catalog = {}
    for raw in archive.read(size).decode("utf-8-sig").splitlines():
        key, sep, value = raw.partition("#")[0].partition(":")
        if not sep:
            continue
        if key.strip() == "ChalName":
            name = value.strip()
            if name in catalog:
                raise ValueError(f"Duplicate challenge {name}")
            record = catalog[name] = {}
        elif catalog:
            record[key.strip()] = [part.strip() for part in value.split(",")]

    result = {}
    if len(catalog) != len(rows):
        raise ValueError("Challenge catalog size differs from the log")
    for number, (name, entry) in enumerate(catalog.items(), start=1):
        if rows["challenge", number][0] != name:
            raise ValueError(f"Wrong challenge at {number}")
        # The test picks solo Filia for each 'Any' team. Fixed teams may
        # have duplicates, so count the slots without deduplicating names.
        teams = [entry["PlayerTeam"], entry["EnemyTeam"]]
        life = [[int(entry["Health"][2 * side]) / 100.0] * len(team)
                for side, team in enumerate(teams)]
        meter = [int(entry["Meter"][i]) * 100 for i in (0, 2)]
        result[name] = int(entry["TimeLimit"][0]), life, meter
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("exe", "data", "gfs", "log"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--module-dir", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--challenges", action="store_true",
                        help="Read the challenge-moves log and ui.gfs instead of Story routes")
    parser.add_argument("--subset", action="store_true",
                        help="Validate only the supplied Story startup rows; no full-route coverage claim")
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32, UC_HOOK_CODE
    from unicorn.x86_const import (UC_X86_REG_EDI, UC_X86_REG_EBP, UC_X86_REG_ESP,
                                  UC_X86_REG_EIP, UC_X86_REG_EAX, UC_X86_REG_MXCSR)

    raw = args.exe.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        parser.error("Original executable SHA-256 differs from the verified build")
    if args.challenges and args.subset:
        parser.error("--subset applies only to Story startup rows")
    rows = read_rows(args.log, args.challenges, args.subset)
    source = args.data / ("ui.gfs" if args.challenges else "core.gfs")
    listing = subprocess.run([str(args.gfs.resolve()), str(source.resolve())], capture_output=True,
                             encoding="utf-8", errors="replace", check=True, timeout=60).stdout
    entries = {}
    for line in listing.splitlines()[1:]:
        start, size, _, name = line.split("\t", 3)
        entries[name] = int(start), int(size)

    pe = pefile.PE(data=raw)
    machine = Uc(UC_ARCH_X86, UC_MODE_32)
    image = pe.OPTIONAL_HEADER
    machine.mem_map(image.ImageBase, (image.SizeOfImage + 4095) & ~4095)
    machine.mem_write(image.ImageBase, pe.get_memory_mapped_image())
    game, rules, stack = 0x2000000, 0x2004000, 0x201f000
    machine.mem_map(game, 0x20000)

    def put(addr, value, fmt="I"):
        machine.mem_write(addr, struct.pack("<" + fmt, value))

    def get(addr, fmt="I"):
        return struct.unpack("<" + fmt, machine.mem_read(addr, 4))[0]

    # Supply offline settings for the lobby and forced-timer predicates.
    def offline(uc, _addr, _size, _data):
        sp = uc.reg_read(UC_X86_REG_ESP)
        uc.reg_write(UC_X86_REG_EAX, 0)
        uc.reg_write(UC_X86_REG_ESP, sp + 4)
        uc.reg_write(UC_X86_REG_EIP, get(sp))

    for target in (0x5af6d0, 0x5b9e60):
        machine.hook_add(UC_HOOK_CODE, offline, begin=target, end=target)

    mismatches = []
    slots = 0
    with source.open("rb") as archive:
        if args.challenges:
            catalog = challenge_overrides(archive, entries, rows)
        else:
            unique_files = check_routes(archive, entries, rows, args.subset)
        for key, (name, ticks, teams) in rows.items():
            if args.challenges:
                seconds, life, meter = catalog[name]
            else:
                start, size = entries[name]
                archive.seek(start)
                seconds, life, meter = overrides(archive.read(size).decode("utf-8-sig"))
            machine.mem_write(game, bytes(0x20000))
            put(game + 0x2a98, rules)
            put(game + 0x3d4, 99)
            put(game + 0x3d8, 99)
            put(stack - 0x178, game)
            machine.mem_write(rules, struct.pack("<15f", *([-1] * 15)))
            put(rules, seconds, "f")
            active = []
            for side, (stock, members) in enumerate(teams):
                if len(members) != len(life[side]):
                    raise ValueError(f"Wrong member count at {key}")
                put(rules + 4 + side * 4, meter[side], "f")
                for slot, (base, current, recoverable, maximum) in enumerate(members):
                    index = side * 3 + slot
                    entity = game + 0x5000 + index * 0x1000
                    defaults = entity + 0x800
                    put(game + 0x1d4 + index * 4, entity)
                    put(rules + 0x24 + index * 4, life[side][slot], "f")
                    put(entity + 0x2e8, defaults)
                    put(entity + 0x330, defaults)
                    for addr in (entity + 0x100, entity + 0x104, defaults + 0x100):
                        put(addr, base, "f")
                    put(entity + 0x108, 100, "f")
                    # Only the point stores the team's meter in the host.
                    host = [current, recoverable, maximum]
                    if slot == 0:
                        host.append(stock)
                    active.append((index, entity, host))
            machine.reg_write(UC_X86_REG_EDI, game)
            machine.reg_write(UC_X86_REG_EBP, stack)
            machine.reg_write(UC_X86_REG_ESP, stack - 0x400)
            machine.reg_write(UC_X86_REG_MXCSR, 0x1f80)
            machine.emu_start(0x58a36f, 0x58a7ba, count=2000)
            if machine.reg_read(UC_X86_REG_EIP) != 0x58a7ba:
                raise RuntimeError("Native fight setup did not reach the expected endpoint")
            # The host represents the native unlimited-clock sentinel with zero.
            clock = max(0, get(game + 0x3b8, "i"))
            if clock != ticks:
                mismatches.append([key, "clock", clock, ticks])
            for index, entity, host in active:
                offsets = (0x100, 0x104, 0x900, 0x108)[:len(host)]
                values = [get(entity + offset, "f") for offset in offsets]
                if values != host:
                    mismatches.append([key, index, values, host])
                slots += 1

    report = {"executable_sha256": DIGEST, "cases": len(rows), "fighter_slots": slots,
              "mode": "challenges" if args.challenges else "story",
              "coverage": "selected_startup_rows" if args.subset else "complete_routes",
              "mismatch_count": len(mismatches), "mismatches": mismatches[:20],
              "scope": "Startup, shared base life, offline 99-count settings. Excludes match simulation."}
    if not args.challenges:
        report["fight_files"] = unique_files
    output = json.dumps(report, indent=2)
    print(output)
    if args.report:
        args.report.write_text(output + "\n", encoding="utf-8")
    return int(bool(mismatches))


if __name__ == "__main__":
    sys.exit(main())
