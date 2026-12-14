"""Compare reserve super commands with FUN_0046dc00 on the original x86 build."""

from collections import Counter
import struct

from original_commands import install_condition


def compare_sequels(path, load, cpu, entity, history, items, result, stack, stop, failures):
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP

    def put(where, fmt, *values):
        cpu.mem_write(where, struct.pack("<" + fmt, *values))

    # FUN_0048bec0 resolves the point (0x19) through the enemy twice.
    # Keep both actors separate so the point's freeze, chain and damage
    # state cannot be satisfied by fields on the incoming teammate.
    arena = entity + 0x20000
    cpu.mem_map(arena, 0x10000)
    enemy, point = entity + 0x1000, entity + 0x2000
    cpu.mem_write(entity, bytes(0x3000))
    put(entity + 0x2D8, "I", enemy)
    put(enemy + 0x2D8, "I", point)
    put(history, "4I", items, items + 64 * 28, items + 64 * 28, 63)
    mirror = (4, 3, 2, 1, 0, 7, 6, 5, 8)
    neutral = bytes([8, 10, 10] + [4] * 15 + [0] * 10)
    cpu.mem_write(items, neutral * 64)
    motions = ((2, 1, 0), (2, 3, 4), (0, 2, 1))
    costs = (99.5, 100, 199.5, 200, 399.5, 400)
    names = ("filia", "cerebella", "peacock", "parasoul", "msfortune", "painwheel", "valentine",
             "squigly", "fukua", "double", "bigband", "eliza", "beowulf", "annie", "umbrella",
             "marie", "blackdahlia", "robofortune")
    seen, accepted = set(), Counter()
    mismatches = links = 0
    trajectories = set()
    current = None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        name, *raw = line.split()
        if name == "leap":
            name, side, facing, origin, low, high, *samples = raw
            key = (name, int(side), int(facing))
            if name != current or key in trajectories or len(samples) != 84:
                raise ValueError("Missing or duplicate leap data")
            trajectories.add(key)
            prep, loop = [next(m for m in moves if m["name"] == label)
                          for label in ("DHC_Leap_Prep", "DHC_Leap_Loop")]
            native = original_leap(cpu, entity, stack, stop, prep, loop, gravity,
                                   float(origin), float(low), float(high), int(facing))
            for tick, values in enumerate(native):
                actual = list(map(float, samples[4 * tick:4 * tick + 4]))
                if struct.pack("<4f", *actual) != struct.pack("<4f", *values):
                    mismatches += 1
                    if len(failures) < 10:
                        failures.append(dict(leap=key, tick=tick, original=values, actual=actual))
            continue
        right, direction, buttons, edge, mode, actual = map(int, raw)
        key = (name, right, direction, buttons, edge, mode)
        if key in seen or name not in names:
            raise ValueError("Duplicate or unexpected reserve input")
        seen.add(key)
        if name != current:
            current = name
            fighter = load(name)
            moves, gravity = fighter["moves"], fighter["initial"][0x36]
            offscreen = next(m for m in moves if m["name"] == "Offscreen_Idle_Loop")
            commands = []
            for link in offscreen["transitions"]:
                target = link["target"]
                label = moves[target]["name"]
                if label.startswith("DHC") and label[3:].isdigit():
                    node = install_condition(cpu, arena + 1024 * len(commands), link["condition"])
                    commands.append((node, target))
            links += len(commands)

        def sample(i, d):
            row = bytearray(neutral)
            row[0] = d if right else mirror[d]
            value = ((4, 4, 0), (3, 3, 1), (4, 4, 3))[edge][i]
            for j in range(6):
                if buttons >> j & 1:
                    row[j + 3] = value
            for group, start in ((buttons & 7, 7), (buttons >> 3, 6)):
                for j in range(bin(group).count("1")):
                    row[3 + start + 2 * j] = value
            return bytes(row)

        cpu.mem_write(items + 61 * 28, b"".join(sample(i, d) for i, d in enumerate(motions[direction])))
        put(entity + 0xE0, "f", 1 if right else -1)
        put(entity + 4 * 0x1A, "f", 2 if mode == 6 else 1)
        put(entity + 4 * 0x87, "f", mode == 7)
        put(point + 4 * 0x42, "f", costs[mode] if mode < len(costs) else 400)
        put(point + 4 * 0x48, "f", mode != 8)
        put(point + 4 * 6, "f", mode == 9)
        put(point + 4 * 10, "f", mode == 10)
        put(point + 4 * 0x86, "ff", 3 if mode == 11 else 1, mode == 12)
        put(point + 4 * 0x89, "f", -1 if mode == 13 else 0)
        expected = 0
        for node, target in commands:
            put(stack, "7I", stop, history, 0, right, entity, result, result + 4)
            cpu.reg_write(UC_X86_REG_ESP, stack)
            cpu.reg_write(UC_X86_REG_ECX, node)
            cpu.emu_start(0x46DC00, stop, count=2000000)
            if cpu.reg_read(UC_X86_REG_EIP) != stop:
                raise RuntimeError("Reserve command scan did not return")
            if cpu.reg_read(UC_X86_REG_EAX) & 255:
                expected = target
                break
        accepted[name] += bool(expected)
        if actual != expected:
            mismatches += 1
            if len(failures) < 10:
                failures.append(dict(sequel=key, original=expected, actual=actual))
    required = {(n, r, d, b, e, m) for n in names for r in (0, 1) for d in range(3)
                for b in (3, 24, 40, 7, 9) for e in range(3) for m in range(14)
                if m < 6 or (e == 0 and b in (3, 24))}
    if seen != required or links != 229:
        raise RuntimeError("Incomplete reserve comparison")
    if trajectories != {(n, s, r) for n in names for s in (0, 1) for r in (0, 1)}:
        raise RuntimeError("Incomplete leap trajectories")
    return len(seen), accepted, 21 * len(trajectories), mismatches


def original_leap(cpu, entity, stack, stop, prep, loop, gravity, x, low, high, right):
    """Run the original launch records, direction remap and 20 airborne steps."""
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EIP,
                                   UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_XMM4)
    base, cursor = entity + 0x3000, entity + 0x3400

    def put(address, fmt, *values):
        cpu.mem_write(address, struct.pack("<" + fmt, *values))

    def slot(index):
        return struct.unpack("<f", cpu.mem_read(entity + index * 4, 4))[0]

    def run(start, end):
        cpu.emu_start(start, end, count=20000)
        if cpu.reg_read(UC_X86_REG_EIP) != end:
            raise RuntimeError("Reserve movement did not return")

    def execute(script, predicate=False):
        if not script or len(script) > 50:
            raise ValueError("Unexpected leap script")
        for i, (op, check, left, other, dest) in enumerate(script):
            if check != predicate:
                raise ValueError("Unexpected leap expression")
            following = cursor + (i + 1) * 36 if i + 1 < len(script) else 0
            put(cursor + i * 36, "9I", *left, *other, *dest, int(check), following, op)
        if predicate:
            put(stack, "II", stop, cursor)
            cpu.reg_write(UC_X86_REG_ESP, stack)
            cpu.reg_write(UC_X86_REG_ECX, entity)
            run(0x4918F0, stop)
            return bool(cpu.reg_read(UC_X86_REG_EAX) & 255)
        # The record handler applies the chain in order and reverses the
        # local X velocity if the script changed the facing direction.
        put(base + 12, "I", cursor)
        cpu.reg_write(UC_X86_REG_EAX, base)
        cpu.reg_write(UC_X86_REG_ESI, entity)
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_ESP, stack - 0x800)
        run(0x49B16C, 0x49B1B2)

    # Use the measured origin and camera edges at the last hidden frame.
    # The vertical reset to ground has already taken place at that point.
    put(entity + 0x2E8, "I", entity + 0x6000)
    put(entity + 0x6000 + 0xD8, "f", gravity)
    for key, value in ((0x0F, low), (0x10, high), (0x36, gravity), (0x38, 1 if right else -1),
                       (0x9E, 0), (0x9F, 0), (0xA0, x), (0xA1, 0), (0xAB, 20)):
        put(entity + 4 * key, "f", value)
    for frame in prep["frames"][5:]:
        for _ in range(frame["ticks"]):
            execute(frame["script"])
            for variant in frame["variants"]:
                step, = variant["condition"]["steps"]
                if step["directions"][0] != 9 or any(b != 10 for b in step["buttons"]):
                    raise ValueError("Unexpected input on DHC leap")
                if execute(step["tests"], True):
                    execute(variant["script"])
    # Seed the accumulator with the previous position. The original
    # adds movement in world coordinates before reducing vertical speed.
    put(entity + 0x328, "ff", slot(0xA0), slot(0xA1))
    execute(loop["frames"][0]["script"])
    for tick in range(21):
        if tick:
            cpu.reg_write(UC_X86_REG_EBP, stack)
            cpu.reg_write(UC_X86_REG_ESI, entity)
            cpu.reg_write(UC_X86_REG_ESP, stack - 0x800)
            cpu.reg_write(UC_X86_REG_XMM4, 0)
            run(0x49BA6C, 0x49BB7D)
        px, py = struct.unpack("<ff", cpu.mem_read(entity + 0x328, 8))
        yield px, max(0.0, py), slot(0x9E), slot(0x9F)
