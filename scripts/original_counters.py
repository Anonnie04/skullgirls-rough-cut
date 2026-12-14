"""Execute the projectile response links and the meter records on the original x86 runtime."""

from itertools import product
import struct

from original_armor import apply_hit
from original_flights import set_categories
from original_floor import AirRecords, bits, number


def projectile(load, kind, assist):
    table = load("peacock")["children"][28 + kind if kind < 3 else 33]
    setup = table["moves"][0 if kind < 3 else 3 if assist else 18]
    hit = next(p["hit"] for f in setup["frames"] for p in [f, *f["variants"]] if p["hit"])
    return table, hit


def defense(native, load, kind, right, assist, valentine, elapsed):
    table = load("valentine" if valentine else "cerebella")
    shot, hit = projectile(load, kind, assist)
    body = AirRecords(native, table, not right, 0, 2500, 0, 0, 0)
    enemy = body.actor + 0x2000
    source = native.entity + 0x7000
    native.cpu.mem_write(source, bytes(0x1000))
    native.put(body.actor + 0x2E0, "I", source)
    native.put(enemy + 0x42 * 4, "f", 2.5)
    init = shot["initial"]
    native.put(source, f"{len(init)}f", *init)
    native.put(source + 0x38 * 4, "f", 1 if right else -1)
    native.put(source + 0xAF * 4, "f", 1)
    native.put(source + 0x2D4, "II", enemy, body.actor)
    attack = shot["moves"][2 if kind == 0 else 1 if kind < 3 else 3 if assist else 18]
    set_categories(native, source, attack["categories"])
    for slot, value in {5: 1, 6: 1, 7: 0, 0x1B: 1, 0x34: hit["stop"], 0x35: hit["stun"],
                        0x40: 15500, 0x41: 15500, 0x42: 500, 0x46: 0, 0x53: 1,
                        0x54: hit["damage"], 0x59: hit["meter"], 0x5A: hit["extra_flags"] & 1,
                        0x5C: hit["meter"]}.items():
        body.set(slot, value)
    moves = table["moves"]
    if not valentine:
        # s.Reflect decrements A8 once per non-immediate pass, including
        # the first. These incoming shots have no exception categories.
        body.dispatch(moves[182]["frames"][0]["script"])
        body.set(0x3A, 0)
        tick = moves[182]["tick"]["frame"]["variants"][0]
        for _ in range(elapsed + 1):
            if body.matches(tick["condition"]):
                body.dispatch(tick["script"])
        for link in moves[182]["transitions"]:
            if link["target"] in (183, 245) and body.matches(link["condition"]):
                return link["target"] == 183
        raise ValueError("Missing s.Reflect response")
    startup = moves[227]["frames"]
    live = sum(r["ticks"] for r in startup[1:6:2])
    body.dispatch(startup[0]["script"])
    if elapsed >= live:
        body.dispatch(startup[6]["script"])
    branch = next(link["target"] for link in moves[227]["transitions"]
                  if link["target"] in (228, 229) and body.matches(link["condition"]))
    if branch == 228:
        body.dispatch([e for e in hit["scripts"][1] if e[4] == [1, 0x5D]])
        # The child itself has neither a point slot nor a reserve number.
        # Entering the dummy is restricted to an eligible attacking body.
        for link in moves[228]["transitions"]:
            if link["target"] == 231 and body.matches(link["condition"]):
                raise ValueError("Unexpected Countervenom success against a projectile")
        branch = moves[228]["successor"]
    if branch != 229:
        raise ValueError("Failed counter did not reach the meter deduction")
    body.dispatch(moves[branch]["frames"][0]["script"])
    apply_hit(body, table, hit["scripts"][1])
    return [15500 - body.slot(0x40), body.slot(0x42),
            struct.unpack("<f", native.cpu.mem_read(enemy + 0x42 * 4, 4))[0]]


def compare_counters(native, path, load, failures):
    remaining = {(*k, lag) for k in product(range(2), range(2), (0, 1, 2, 5), range(2), range(2))
                 for lag in (-1, 3, 9, 25) if lag != 9 or k[2] < 3}
    control = meters = windows = reflected = errors = 0
    late_meter = late_diamonds = 0
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        marker, *data = line.split()
        if marker != "D":
            raise ValueError(f"Unexpected projectile defense row {line}")
        key = tuple(map(int, data[:6]))
        side, right, kind, assist, valentine, lag = key
        remaining.remove(key)
        handoff, entered, tick, caught, diamond, returned, target, incoming, outgoing = map(int, data[6:15])
        if lag < 0:
            control += 1
            continue
        if entered < 0 or tick < entered:
            raise ValueError(f"Invalid defense input at {key}")
        expected = defense(native, load, kind, right, assist, valentine, tick - entered)
        if valentine:
            meters += 1
            late_meter += int(tick >= handoff)
            actual = [incoming] + [number(bits(float(v))) for v in data[15:]]
        else:
            windows += 1
            reflected += int(caught >= 0)
            actual = caught >= 0
            late_diamonds += int(actual and tick >= handoff)
        if expected != actual:
            errors += 1
            if len(failures) < 20:
                failures.append(dict(projectile_counter=key, expected=expected, actual=actual))
    if remaining:
        raise ValueError(f"Incomplete projectile counters {sorted(remaining)}")
    return dict(controls=control, counter_meter=meters, deflector_windows=windows,
                reflected=reflected, counters_after_exit=late_meter,
                reflects_after_exit=late_diamonds, errors=errors)
