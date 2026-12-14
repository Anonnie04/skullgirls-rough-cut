"""Compare movement and hitstop on both sides of a direct contact."""

from itertools import product
import struct

from original_floor import AirRecords, bits, number


def motion_records(fighter):
    for index, move in enumerate(fighter["moves"]):
        frames = move["frames"] + ([move["tick"]["frame"]] if move.get("tick") else [])
        for record, frame in enumerate(frames):
            for v, part in enumerate([frame, *frame["variants"]]):
                hit = part.get("hit")
                if hit:
                    for air in range(2):
                        if any(e[4][0] == 0x81 and e[4][1] in (0x34, 0x9E, 0x9F)
                               for e in hit["scripts"][1-air] if not e[1]):
                            yield (index, record, v, air), hit


def feedback(native, fighter, hit, air, blocked, sign, vx=None, vy=-5.25):
    body = AirRecords(native, fighter, sign < 0, 0, 850 + 145 * sign, 175 if air else 0, 0, 3 if air else 0)
    source = body.actor + 0x2000
    initial = fighter["initial"]
    native.put(source, f"{len(initial)}f", *initial)
    native.put(body.actor + 0x2E0, "I", source)
    native.put(source + 0x2E8, "I", body.actor + 0x1000)
    if vx is None:
        vx = 15 if sign > 0 else -6.25
    for slot, value in ((0x38, sign), (0x40, 14300), (0x1B, 1), (0xA0, 850), (0xA1, 50),
                        (0x9E, vx), (0x9F, vy), (0x34, hit["stop"])):
        native.put(source + 4 * slot, "f", value)
    for slot, value in ((5, not air), (6, not blocked), (7, blocked), (0x1B, 1), (0x34, hit["stop"]),
                        (0x35, hit["stun"]), (0x3B, 2 if air else 3), (0x5D, 0)):
        body.set(slot, value)
    body.dispatch([e for e in hit["scripts"][1-air] if e[4][0] in (1, 32, 129, 160)])
    stop = int(struct.unpack("<f", native.cpu.mem_read(source + 4 * 0x34, 4))[0])
    return [stop, *struct.unpack("<ff", native.cpu.mem_read(source + 4 * 0x9E, 8))]


# In addition to writes back to the attacker, test the victim's unblocked
# reaction to the source flags, speeds, world positions and body gap.
def reads_source(operand):
    flags, slot = operand
    return (flags in (0x81, 0xA0, 0xA2, 0x11, 0x30, 0x32)
            or flags == 1 and slot in (0x17, 0x18, 0x1B, 0xA0, 0xA1))


def incoming(native, fighter, hit, air, distant, sign, edges):
    from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
    gap = 480 if distant else 145
    body = AirRecords(native, fighter, sign < 0, 0, 850 + gap * sign,
                      native.floor + (175 if air else 0), 0, 3 if air else 0)
    source = body.actor + 0x2000
    initial = fighter["initial"]
    native.put(source, f"{len(initial)}f", *initial)
    native.put(body.actor + 0x2E0, "I", source)
    native.put(source + 0x2D4, "II", source, body.actor)
    native.put(source + 0x2E8, "I", body.actor + 0x1000)
    for slot, value in ((0x38, sign), (0x40, 15500), (0x1B, 1), (0xA0, 850), (0xA1, 50 + native.floor),
                        (0x9E, -6.25 if distant else 15), (0x9F, 21.75 if distant else -5.25),
                        (0x14, 75 if distant else 10), (0x34, hit["stop"])):
        native.put(source + 4 * slot, "f", value)
    # Use the observed local push boxes. The original contact setup computes
    # the signed near-edge distance and both facing slots in world space.
    for address, x, y, bounds in ((source, 850, 50, edges[:2]),
                                  (body.actor, 850 + gap * sign, 175 if air else 0, edges[2:])):
        native.put(address + 0x2F4, "ffii", x, y + native.floor, int(x), int(y + native.floor))
        native.put(address + 0x3CC, "ii", *bounds)
        native.put(address + 0x290, "ff", 1, 1)
    native.put(body.actor + 0x346, "H", int(not air))
    native.put(body.actor + 0x366, "B", 1)
    native.cpu.reg_write(UC_X86_REG_ECX, body.actor)
    native.cpu.reg_write(UC_X86_REG_ESP, native.stack)
    native.run(0x4981D0, 0x498423)
    for slot, value in ((0x1B, 1), (0x34, hit["stop"]),
                        (0x35, hit["stun"]), (0x3B, 2 if air else 3), (0x5D, 0)):
        body.set(slot, value)
    body.dispatch([[1, False, [0, bits(float(distant))], [0, 0], [0xA0, 0]]])
    body.dispatch([e for e in hit["scripts"][1-air] if e[4][0] in (1, 32, 129, 160)])
    return [-body.slot(0x9E), body.slot(0x9F), int(body.slot(0x35)), int(body.slot(0x34)), int(body.slot(0x5D))]


def compare_reads(native, rows, names, load, failures):
    by_name = {name: {} for name in names}
    for tag, name, *fields in rows:
        key = tuple(map(int, fields[:6]))
        if tag != "V" or key in by_name[name] or len(fields) != 15:
            raise ValueError(f"Invalid response sample for {name} {key}")
        by_name[name][key] = list(map(int, fields[6:10])), [number(bits(float(v))) for v in fields[10:]]
    records = errors = dependent = 0
    for name in sorted(names):
        fighter = load(name)
        for index, move in enumerate(fighter["moves"]):
            frames = move["frames"] + ([move["tick"]["frame"]] if move.get("tick") else [])
            for record, frame in enumerate(frames):
                for variant, part in enumerate([frame, *frame["variants"]]):
                    hit = part.get("hit")
                    if not hit:
                        continue
                    for air in range(2):
                        if not any(reads_source(e[2]) or reads_source(e[3])
                                   for e in hit["scripts"][1-air] if not e[1]):
                            continue
                        records += 1
                        results = set()
                        for distant, sign in product((0, 1), (1, -1)):
                            key = index, record, variant, air, distant, sign
                            edges, actual = by_name[name].pop(key)
                            original = incoming(native, fighter, hit, air, distant, sign, edges)
                            results.add(tuple(original))
                            if actual != original:
                                errors += 1
                                if len(failures) < 32:
                                    failures.append(dict(incoming=[name, *key], actual=actual, original=original))
                        dependent += len(results) > 1
        if by_name[name]:
            raise ValueError(f"Unexpected contact samples for {name}")
    if not records:
        raise ValueError("Missing responses")
    return dict(fighters=len({r[1] for r in rows}), records=records, responses=len(rows),
                varying=dependent, errors=errors)


def compare_feedback(native, rows, names, load, failures):
    records = changes = errors = 0
    by_name = {name: {} for name in names}
    for row in rows:
        tag, name, *fields = row
        if tag != "R":
            raise ValueError("Unexpected attacker motion record")
        key = tuple(map(int, fields[:6]))
        if key in by_name[name] or len(fields) != 9:
            raise ValueError(f"Invalid attack feedback sample {name}, {key}")
        by_name[name][key] = [number(bits(float(v))) for v in fields[6:]]
    for name in sorted(names):
        fighter = load(name)
        for key, hit in motion_records(fighter):
            records += 1
            for blocked, sign in product((0, 1), (1, -1)):
                actual = by_name[name].pop((*key, blocked, sign))
                original = feedback(native, fighter, hit, key[3], blocked, sign)
                changes += original != [hit["stop"], 15 if sign > 0 else -6.25, -5.25]
                if actual != original:
                    errors += 1
                    if len(failures) < 32:
                        failures.append(dict(feedback=(name, *key, blocked, sign), actual=actual, original=original))
        if by_name[name]:
            raise ValueError(f"Unexpected feedback samples for {name}")
    fighters = {row[1] for row in rows}
    if not records:
        raise ValueError("No attacker motion records")
    return dict(fighters=len(fighters), records=records, responses=len(rows), changes=changes, errors=errors)
