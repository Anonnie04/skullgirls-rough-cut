"""Replay jab hitstop with a normal, a quarter circle or both using the x86 selector."""

from itertools import product
import struct

from original_commands import install_condition


# The second button can complete another motion in the same window.
# Keep those MP variants in the original transition list too.
MOTIONS = {
    "peacock": (167, 166),
    "parasoul": (186,),
    "filia": (145, 143),
    "cerebella": (191, 189),
    "msfortune": (181, 180),
    "painwheel": (184, 183),
    "valentine": (172, 171),
    "squigly": (211, 209),
    "fukua": (160, 159),
    "double": (160, 158),
    "bigband": (168,),
    "eliza": (175,),
    "beowulf": (195, 194),
    "robofortune": (164, 163),
    "annie": (200, 198),
    "umbrella": (208,),
    "marie": (162, 161),
    "blackdahlia": (192, 191),
}


# When no air special uses this motion, test heavy kick against MP.
AIR_LINKS = {
    "peacock": (142,),
    "parasoul": (200,),
    "filia": (153,),
    "cerebella": (133,),
    "msfortune": (170, 167),
    "painwheel": (197,),
    "valentine": (206, 178),
    "squigly": (266,),
    "fukua": (164, 163),
    "double": (177,),
    "bigband": (176,),
    "eliza": (210, 209),
    "beowulf": (205,),
    "robofortune": (167, 166),
    "annie": (178,),
    "umbrella": (175,),
    "marie": (183,),
    "blackdahlia": (203, 200),
}


def install(cpu, entity, jab, name, medium, targets):
    move, links, flags = entity + 0x600, entity + 0x800, entity + 0x900
    items = entity + 0x5000
    cpu.mem_write(entity, bytes(0x2000))
    cpu.mem_write(entity + 0x3B4, struct.pack("<4I", items, items + 64 * 28, items + 64 * 28, 63))
    cpu.mem_write(entity + 0x2EC, struct.pack("<I", move))
    cpu.mem_write(entity + 0x394, struct.pack("<I", flags))
    cpu.mem_write(entity + 0x2D4, struct.pack("<II", entity, entity + 0x3100))
    # Black Dahlia's shot checks the current move's categories.
    cpu.mem_write(entity + 0x2D0, bytes([1]))
    definition, index, categories = entity + 0x1000, entity + 0x1500, entity + 0x1600
    cpu.mem_write(entity + 0x330, struct.pack("<I", definition))
    cpu.mem_write(definition + 0x2EC, struct.pack("<I", index))
    cpu.mem_write(index, struct.pack("<II", index + 4, move))
    sentinel = entity + 0x1400
    cpu.mem_write(0xC60314, struct.pack("<I", sentinel))
    cpu.mem_write(sentinel, struct.pack("<IIIxB", sentinel, sentinel, sentinel, 1))
    tags = jab["categories"]
    end = categories + 4 * len(tags)
    cpu.mem_write(move + 0x20, struct.pack("<3I", categories, end, end))
    if tags:
        cpu.mem_write(categories, struct.pack(f"<{len(tags)}I", *tags))
    targets = (medium, *targets)
    current = [link for link in jab["transitions"] if link["target"] in targets]
    if len(current) > 30 or {link["target"] for link in current} != set(targets):
        raise ValueError(f"Missing jab links for {name}")
    cpu.mem_write(move + 2, struct.pack("<HII", len(current), 0, links))
    for i, link in enumerate(current):
        node = entity + 0x5800 + i * 1024
        install_condition(cpu, node, link["condition"], buffered=True)
        cpu.mem_write(links + i * 4, struct.pack("<I", node))
    return [link["target"] for link in current]


def select(cpu, entity, links, button, facing, direction, blocked, hold, contact, trial, age, reverse, release, airborne):
    from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_EDI, UC_X86_REG_EIP,
                                   UC_X86_REG_ESI, UC_X86_REG_ESP)
    items, stack = entity + 0x5000, entity + 0x10000
    cpu.mem_write(entity + 0x366, bytes(1))
    cpu.mem_write(entity + 0x900, bytes(4))
    for slot, value in ((1, 1 - blocked), (2, blocked), (3, 1), (5, int(not airborne)), (0x1B, 1),
                        (0x7F, 1), (0x3E, 1 if airborne else 2), (0x42, 500), (0x85, 1), (0x38, 1 if facing else -1)):
        cpu.mem_write(entity + slot * 4, struct.pack("<f", value))

    def scan(lo, hi):
        cpu.reg_write(UC_X86_REG_ESP, stack - 0x800)
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_EDI, entity)
        cpu.emu_start(lo, hi, count=50000)
        if cpu.reg_read(UC_X86_REG_EIP) != hi:
            raise ValueError("Transition selector did not return")

    neutral = bytes([8, 10, 10] + [4] * 15 + [0] * 10)
    samples = bytearray(neutral * 64)

    def write(tick, index, value):
        pos = (63 - tick) * 28 + 3
        samples[pos + index] = value
        samples[pos + (7 if index < 3 else 6)] = value

    write(contact, 0, 0)
    write(contact - 1, 0, 1)
    mp, last = (age, 3) if reverse else (1, age)
    direction = 0 if direction == 2 else 4
    for t in range(1, hold + 1):
        samples[:63 * 28] = samples[28:]
        samples[63 * 28:] = neutral
        if trial != 1 and t in (mp, mp + 1):
            write(0, 1, t - mp)
        if trial != 0 and last - 2 <= t <= last:
            samples[63 * 28] = (2, (2 + direction) // 2, direction)[t - last + 2]
            if release:
                write(0, button, (0, 3, 1)[t - last + 2])
            elif t == last:
                write(0, button, 0)
        if trial != 0 and not release and t == last + 1:
            write(0, button, 1)
        cpu.mem_write(items, bytes(samples))
        scan(0x49876D, 0x498AB1)
    scan(0x499EF5, 0x499FA1)
    index = cpu.reg_read(UC_X86_REG_ESI)
    return links[index] if index < len(links) else -1


def compare_priority(path, jabs, cpu, entity, failures, airborne=False):
    targets = AIR_LINKS if airborne else MOTIONS
    names = ("j.WP", "j.Jab", "j.LP") if airborne else ("s.WP", "s.Jab", "s.LP")
    # Marie's airborne jab freezes for three ticks. Only the final-tick
    # input fits, with the reversed order pressing both buttons at once.
    remaining = {case for case in product(targets, range(2), range(2), range(2), range(2), ("C", "R"))
                 if not (airborne and case[0] == "marie" and not case[3])}
    previous = None
    cases = errors = alternates = 0
    for row in path.read_text(encoding="utf-8-sig").splitlines():
        marker, name, *fields = row.split()
        if marker not in ("C", "R") or len(fields) != 18:
            raise ValueError(f"Invalid priority trace {row}")
        facing, blocked, contact, hold, source, direction, key, age, reverse, *results = map(int, fields)
        if (age not in (4, hold) or age > hold or key not in (64, 128, 512) or direction not in (1, 2)
                or (hold != 3 if airborne and name == "marie" else hold <= 4)):
            raise ValueError("Invalid contact or input timing")
        remaining.remove((name, facing, blocked, int(age == hold), reverse, marker))
        if previous != (name, source):
            origin, medium, jab = jabs[name]
            if source != origin or jab["name"] not in names:
                raise ValueError(f"Unexpected jab for {name}")
            links = install(cpu, entity, jab, name, medium, targets[name])
            previous = name, source
        for trial, actual in enumerate(results[::3]):
            expected = select(cpu, entity, links, key.bit_length() - 5, facing, direction,
                              blocked, hold, contact, trial, age, reverse, marker == "R", airborne)
            cases += 1
            if trial == 2 and expected != targets[name][0]:
                alternates += 1
            if expected != actual or results[3 * trial + 1] <= 0 or results[3 * trial + 2] != 1:
                errors += 1
                if len(failures) < 10:
                    failures.append(dict(priority=[name, facing, blocked, age, reverse, trial, marker],
                                         expected=expected, actual=actual))
    if remaining:
        raise ValueError(f"Missing priority trials: {len(remaining)}")
    return dict(cases=cases, fighters=len(targets), alternate_choices=alternates, errors=errors)
