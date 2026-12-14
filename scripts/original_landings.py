"""Check original jump landing records and the first available grounded attack."""

from collections import Counter
import struct

from original_commands import install_condition


def compare_landings(path, load, cpu, entity, history, items, result, stack, stop, failures):
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDI, UC_X86_REG_EIP,
                                   UC_X86_REG_ESP)

    def put(where, fmt, *values):
        cpu.mem_write(where, struct.pack("<" + fmt, *values))

    def run(start, end):
        cpu.emu_start(start, end, count=25000)
        if cpu.reg_read(UC_X86_REG_EIP) != end:
            raise RuntimeError("Landing comparison did not return")

    arena = entity + 0x30000
    cpu.mem_map(arena, 0x80000)
    move, clip, records, defaults = (entity + i for i in (0x1000, 0x1040, 0x1100, 0x2000))
    code = entity + 0x3000
    put(history, "4I", items, items + 64 * 28, items + 64 * 28, 63)
    neutral = bytes([8, 10, 10] + [4] * 15 + [0] * 10)
    cpu.mem_write(items, neutral * 64)

    def script(expressions):
        if not expressions:
            return
        for i, (op, test, left, other, dest) in enumerate(expressions):
            if test:
                raise ValueError("Unexpected comparison in a landing script")
            following = code + 36 * (i + 1) if i + 1 < len(expressions) else 0
            put(code + i * 36, "9I", *left, *other, *dest, 0, following, op)
        put(stack, "2I", stop, code)
        cpu.reg_write(UC_X86_REG_ECX, entity)
        cpu.reg_write(UC_X86_REG_ESP, stack)
        run(0x4918C0, stop)

    def matched(node, right):
        put(stack, "7I", stop, history, 0, right, entity, result, result + 4)
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.reg_write(UC_X86_REG_ECX, node)
        run(0x46DC00, stop)
        return bool(cpu.reg_read(UC_X86_REG_EAX) & 255)

    def enter(index):
        frames = table[index]["frames"]
        put(entity + 0x3A4, "ii", -1, 0)
        put(move + 0x10, "I", clip)
        put(clip, "I", records)
        put(clip + 12, "H", len(frames))
        for i, frame in enumerate(frames):
            address = records + 0x100 + 0x40 * i
            put(records + i * 4, "I", address)
            put(address + 0x18, "H", frame["ticks"])
        return index

    def clock():
        # Tick the original record clock, including its duration reload.
        cpu.reg_write(UC_X86_REG_EDI, entity)
        cpu.reg_write(UC_X86_REG_ECX, move)
        run(0x49A0C1, 0x49A139)
        return struct.unpack("<i", cpu.mem_read(entity + 0x3A4, 4))[0]

    def timeline(relative, right):
        # Start grounded with the previous downward velocity still available.
        cpu.mem_write(entity, bytes(0x1000))
        put(entity + 0x2E8, "I", defaults)
        put(entity + 0x6C, "f", 1)
        put(entity + 0x14, "f", 1)
        put(entity + 0xF8, "f", 2)
        put(entity + 0x278, "ff", relative, -1)
        put(entity + 0xE0, "f", 1 if right else -1)
        put(entity + 0x5C, "f", 1 if right else -1)
        put(entity + 0xD8, "f", gravity)
        put(defaults + 0xD8, "f", gravity)
        cpu.mem_write(items + 63 * 28, neutral)
        current = enter(landing)
        for _ in range(5):
            # 00498ae0 immediately scans the new state's commands when
            # 0049a7f0 sets slot 3a. Variants on these landing records
            # select presentation and facing, with no change to the clock.
            for _ in range(16):
                for node, target in branches[current]:
                    if target in table and target != normals and matched(node, right):
                        current = enter(target)
                        break
                index = clock()
                if index >= len(table[current]["frames"]):
                    current = enter(table[current]["successor"])
                    index = clock()
                frame = table[current]["frames"][index]
                if any(v.get("duration") is not None or
                       any(e[4] == [1, 0x3A] for e in v["script"]) for v in frame["variants"]):
                    raise ValueError("Conditional landing timing requires a separate check")
                put(entity + 0xE8, "f", 0)
                script(table[current]["script"])
                script(frame["script"])
                if struct.unpack("<f", cpu.mem_read(entity + 0xE8, 4))[0] == 0:
                    break
            else:
                raise RuntimeError("Immediate landing loop")
            # Commands apply to the state reached after all immediate markers.
            yield current
            cpu.mem_write(items + 63 * 28, neutral)

    def command(current, right, number):
        row = bytearray(neutral)
        row[0] = (4 if right else 0) if number == 13 else 2 if number >= 6 and number < 12 else 8
        for button in ((0, 3) if number >= 12 else (number % 6,)):
            row[3 + button] = row[3 + (7 if button < 3 else 6)] = 0
        cpu.mem_write(items + 63 * 28, bytes(row))
        for node, target in branches[current]:
            if target in table and target != normals:
                continue
            if not matched(node, right):
                continue
            if target != normals:
                return target
            for inner, entry in branches[normals]:
                if matched(inner, right):
                    return entry
            raise ValueError("Unresolved normal dispatcher entry")
        return -1

    seen = set()
    cases = errors = 0
    windows = Counter()
    last, previous = None, None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        name, *data = line.split()
        right, relative, tick, *actual = map(int, data)
        key = (name, right, relative, tick)
        if key in seen or len(actual) != 16:
            raise ValueError("Invalid landing trace")
        seen.add(key)
        if name != last:
            last = name
            fighter = load(name)
            moves, gravity = fighter["moves"], fighter["initial"][0x36]
            choices = {}
            table = {m["index"]: m for m in moves if m["name"].startswith("JumpLand") or m["name"] == "Normals"}
            landing, normals = [next(i for i, x in table.items() if x["name"] == label)
                                for label in ("JumpLand", "Normals")]
            branches = {}
            count = 0
            for i, x in table.items():
                branches[i] = []
                for link in x["transitions"]:
                    target = link["target"]
                    if i != normals and target not in table and not moves[target]["name"].startswith("s.Throw"):
                        continue
                    branches[i].append((install_condition(cpu, arena + 1024 * count, link["condition"]), target))
                    count += 1
        if key[:3] != previous:
            previous = key[:3]
            scan = timeline(relative, right)
        source = next(scan)
        for number, selected in enumerate(actual[:13] + [actual[14]]):
            target = command(source, right, number)
            direction = -1
            if target >= 0:
                entry = moves[target]
                if entry["name"] in ("s.Throw_Fwd", "s.Throw_Back"):
                    direction = int(entry["name"] == "s.Throw_Back")
                frames = entry["frames"]
                if len(frames) == 1 and any(e[4] == [1, 0x3A] for e in frames[0]["script"]):
                    # A throw marker sets b0 before the common attempt.
                    # Head, charge and chair checks choose the visible
                    # normal on the same tick under default resources.
                    if direction >= 0:
                        script(frames[0]["script"])
                        direction = int(struct.unpack("<f", cpu.mem_read(entity + 0x2C0, 4))[0])
                    if target not in choices:
                        choices[target] = []
                        for link in entry["transitions"]:
                            if target < link["target"] <= target + 3:
                                choices[target].append((install_condition(cpu, arena + 1024 * count, link["condition"]), link["target"]))
                                count += 1
                    target = next((out for node, out in choices[target] if matched(node, right)), entry["successor"])
            host_direction = actual[13 if number == 12 else 15] if number >= 12 else -1
            cases += 1
            if target >= 0:
                windows[tick] += 1
            if target != selected or direction != host_direction:
                errors += 1
                if len(failures) < 10:
                    failures.append(dict(landing=key, action=number, original=(target, direction), actual=(selected, host_direction)))
    names = {n for n, _, _, _ in seen}
    if len(names) != 18 or seen != {(n, r, d, t) for n in names for r in (0, 1)
                                   for d in (-1, 0, 1) for t in range(1, 6)}:
        raise RuntimeError("Incomplete landing comparisons")
    return cases, windows, errors
