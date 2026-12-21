"""Validate Black Dahlia's barrel command and its authored identifiers.

The archived return-command comparison used a two-tick launch delay. This
probe checks the complete measured launch schedule and final position.
"""

from copy import deepcopy
from itertools import product

from original_floor import AirRecords, bits


def check_identifier(native, fighter, script, condition, slot, owner, failures):
    """Dispatch the original identifier write and both word comparisons."""
    write, = (op for op in script if op[2][0] == 0x24 and op[4] == [1, slot])
    link = deepcopy(condition)
    step = link["steps"][0]
    test, = (op for op in step["tests"] if op[0] == 0x16 and op[4] == write[2])
    step["tests"] = [test]
    actor = AirRecords(native, fighter, True, 0, 0, 0, 0, 0)
    source = actor.actor
    actor.dispatch([write])
    word = native.get(source - native.entity + slot * 4, "I")[0]
    if word != write[2][1]:
        failures.append(dict(identifier=hex(word), expected=hex(write[2][1])))
    if owner:
        actor.actor += 0x2000
        native.put(actor.actor + 0x2E4, "I", source)
    for payload, opcode in product((word, word ^ 1, 0, 0x80000000), (0x16, 0x17)):
        native.put(source + slot * 4, "I", payload)
        test[0] = opcode
        if actor.matches(link) != ((payload == write[2][1]) == (opcode == 0x16)):
            failures.append(dict(identifier=hex(word), opcode=opcode, payload=hex(payload)))
    return word


def compare_barrel_trace(native, path, load, failures):
    dahlia = load("blackdahlia")
    hunger = load("umbrella")["children"]
    marie = load("marie")
    expected = check_identifier(native, dahlia, dahlia["moves"][228]["frames"][18]["script"],
                                dahlia["children"][30]["moves"][1]["transitions"][0]["condition"],
                                0xAD, True, failures)
    check_identifier(native, dahlia, hunger[0]["moves"][0]["tick"]["frame"]["variants"][20]["spawns"][0]["script"],
                     hunger[8]["moves"][0]["transitions"][3]["condition"], 0xA8, False, failures)
    check_identifier(native, dahlia, marie["moves"][149]["frames"][0]["spawns"][0]["script"],
                     marie["children"][37]["moves"][10]["tick"]["frame"]["variants"][1]["condition"],
                     0xAA, False, failures)

    # Original child 30, ticks relative to the kick. Emission speed, first
    # displacement, final move, and terminal X in each direction.
    rolls = {384: (11, 10.6, 11, 1695.79993, 2054.19995),
             640: (22, 21.6, 5, 2144., 1605.99963),
             768: (29, 29, 5, 2760.79980, 989.198975),
             896: (29, 29, 5, 2760.79980, 989.198975)}
    remaining = set(product(range(2), range(2), rolls))
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        marker, *fields = line.split()
        if marker != "B" or len(fields) != 13:
            raise ValueError(f"Bad barrel trial {line}")
        side, right, keys, entry, emitted, signal, rolling, last, word = map(int, fields[:9])
        start, speed, first, end = map(float, fields[9:])
        remaining.remove((side, right, keys))
        initial, step, final, right_x, left_x = rolls[keys]
        if (word != expected or entry != 228 or emitted != 11 or signal != 52 or rolling != signal
                or start != (1550 if right else 2200) or speed != initial or last != final
                or bits(first) != bits(start + (step if right else -step))
                or bits(end) != bits(right_x if right else left_x)):
            failures.append(dict(barrel=line, expected=hex(expected)))
    if remaining:
        raise ValueError(f"Missing barrel cases {remaining}")
    return dict(launches=4*len(rolls), identifiers=3, word_tests=24)
