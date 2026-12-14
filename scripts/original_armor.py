"""Evaluate armor contacts using the installed move overrides and x86 script engine."""

from itertools import product
from math import floor
import struct

from original_floor import AirRecords, bits, number


def apply_hit(body, fighter, incoming=()):
    # Run both parts of the long damage record inside the fixture's
    # per-dispatch instruction budget. No local slot resets in between.
    frames = next(m for m in fighter["moves"] if m["name"] == "s.Hit")["frames"]
    body.dispatch(frames[0]["script"])
    # Record flag 1 consumes the pending hit after the entry clears velocity.
    body.dispatch(incoming)
    script = frames[1]["script"]
    for i in range(0, len(script), 24):
        body.dispatch(script[i:i+24])
    for part in frames[1]["variants"]:
        if body.matches(part["condition"]):
            body.dispatch(part["script"])


def armor_moves(fighter):
    for i, move in enumerate(fighter["moves"]):
        if not move["tick"]:
            continue
        for part in move["tick"]["frame"]["variants"]:
            if {0x40, 0x7B} <= {e[4][1] for e in part["script"] if e[4][0] == 1}:
                yield i
                break


def contact(native, fighter, opponent, move, trial):
    """Supply one scaled hit, then run the tag check, override and meter writes."""
    body = AirRecords(native, fighter, False, 0, 1905, 0, 0, 0)
    enemy = body.actor + 0x2000
    initial = opponent["initial"]
    native.put(enemy + 0x2E8, "I", enemy + 0x600)
    native.put(enemy + 0x600, f"{len(initial)}f", *initial)
    native.put(enemy + 0x42 * 4, "f", 140 if trial % 2 else 15)
    native.put(body.actor + 0x2E0, "I", enemy)
    if trial == 7:
        hit = opponent["children"][0]["moves"][0]["frames"][6]["hit"]
    else:
        attack, frame = {2: (100, 9), 5: (110, 8), 6: (170, 9)}.get(trial, (97, 7))
        hit = opponent["moves"][attack]["frames"][frame]["hit"]
    life = 110 if trial in (3, 4) else 13333
    scale = 0.5 if trial == 2 else 1
    for slot, value in {5: 1, 6: 1, 7: 0, 0x1B: 1, 0x27: move, 0x34: hit["stop"], 0x35: hit["stun"],
                        0x40: life, 0x41: life, 0x42: 40, 0x43: 4700 if trial == 1 else 0, 0x53: scale,
                        0x54: int(hit["damage"] * scale), 0x59: hit["meter"], 0x5C: hit["meter"],
                        0x7B: 1 if trial == 2 else 3}.items():
        body.set(slot, value)
    if trial in (1, 4):
        body.dispatch([[1, False, [0, bits(1)], [0, 0], [32, bits(25)]]])
    body.dispatch(hit["scripts"][1])
    for part in fighter["moves"][move]["tick"]["frame"]["variants"]:
        condition = part["condition"]
        if any(test[:3] == [0x15, True, [1, 6]] for s in condition["steps"] for test in s["tests"]):
            if body.matches(condition):
                body.dispatch(part["script"])
    broken = body.slot(0x7B) < 0
    if broken:
        # On the non-counter sweep the normal s.Hit record awards both
        # meter gains. The attacker starts above the 100 threshold.
        apply_hit(body, fighter)
    meter, = struct.unpack("<f", native.cpu.mem_read(enemy + 0x42 * 4, 4))
    return [int(broken), body.slot(0x7B), max(0, floor(body.slot(0x40))), max(0, floor(body.slot(0x41))),
            body.slot(0x43), body.slot(0x42), meter, body.slot(0x34), body.slot(0x4A), body.slot(0x2A)]


def retaliation(native, filia, painwheel, mode, bank):
    """Standing HP hits Filia during recovery or meets her standing guard."""
    body = AirRecords(native, filia, False, 0, 1905, 0, 0, 0)
    source = body.actor + 0x2000
    native.put(body.actor + 0x2E0, "I", source)
    native.put(source + 0x43 * 4, "f", bank)
    native.put(source + 0x63 * 4, "f", 0.75 if mode == 3 else 0.66)
    blocked = mode == 2
    frame = painwheel["moves"][117]["frames"][35]
    hit = (frame["variants"][0] if blocked else frame)["hit"]
    for slot, value in {5: 1, 6: int(not blocked), 7: int(blocked), 0x1B: 1, 0x40: 15500, 0x41: 15500,
                        0x46: int(not blocked), 0x53: 1, 0x54: hit["damage"]}.items():
        body.set(slot, value)
    body.dispatch(hit["scripts"][1])
    if not blocked:
        apply_hit(body, filia)
    remaining, = struct.unpack("<f", native.cpu.mem_read(source + 0x43 * 4, 4))
    return [floor(body.slot(0x40)), remaining, blocked, hit["damage"]]


def compare_armor(native, path, load, failures):
    moves = [(name, move) for name in ("painwheel", "bigband") for move in armor_moves(load(name))]
    cases = {(name, move, trial) for name, move in moves for trial in range(8)}
    duels = set(product(range(2), range(2), range(6)))
    errors = broken = samples = returns = 0
    filia = load("filia")
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        tag, *fields = line.split()
        if tag == "A":
            key = name, move, trial = fields[0], int(fields[1]), int(fields[2])
            cases.remove(key)
            actual = [number(bits(float(v))) for v in fields[3:]]
            original = contact(native, load(name), filia, move, trial)
            samples += 1
            broken += original[0]
        elif tag == "D":
            side, right, mode, bank, tick, life, remaining, stun, damage = map(int, fields)
            key = side, right, mode
            duels.remove(key)
            if mode not in (0, 2, 3):
                continue
            actual = [life, remaining, bool(stun), damage]
            original = retaliation(native, filia, load("painwheel"), mode, bank)
            returns += 1
        else:
            raise ValueError(f"Invalid armor row {line}")
        if original != actual:
            errors += 1
            if len(failures) < 20:
                failures.append(dict(armor=key, actual=actual, original=original))
    if cases or duels or not samples:
        raise ValueError("Missing armor checks")
    return dict(moves=len(moves), contacts=samples, breaks=broken, retaliations=returns, errors=errors)
