"""Run both incoming scripts in the Gregor trades on the original x86 evaluator."""

from itertools import product
from math import floor

from original_armor import apply_hit
from original_floor import AirRecords, bits, number


def normal(name, actor, move, position):
    attack = actor["moves"][move]
    # Standing HP and MP respectively select the repeated lower-damage
    # tick variant on these two timelines. The default Hunger level
    # leaves Umbrella on the base standing LP.
    if name in ("robofortune", "valentine"):
        variant = 2 if name == "robofortune" else 0
        return attack["tick"]["frame"]["variants"][variant]["hit"]
    return next(r["hit"] for r in reversed(attack["frames"][:position]) if r["hit"])


def response(native, victim, attacker, hit, right):
    body = AirRecords(native, victim, not right, 0, 2000, 0, 0, 0)
    source = body.actor + 0x2000
    initial = attacker["initial"]
    native.put(source, f"{len(initial)}f", *initial)
    native.put(source + 0x2D8, "I", body.actor)
    native.put(source + 0x38 * 4, "f", 1 if right else -1)
    native.put(source + 0x1B * 4, "f", 1)
    native.put(body.actor + 0x2E0, "I", source)
    for slot, value in {5: 1, 6: 1, 7: 0, 0x1B: 1, 0x34: hit["stop"], 0x35: hit["stun"],
                        0x40: 15500, 0x41: 15500, 0x46: 1, 0x53: 1, 0x54: hit["damage"],
                        0x59: hit["meter"], 0x5C: hit["meter"]}.items():
        body.set(slot, value)
    apply_hit(body, victim, hit["scripts"][1])
    return [int(body.slot(0x5D)), 15500 - floor(body.slot(0x40)), body.slot(0x9E), body.slot(0x9F),
            body.slot(0x34), body.slot(0x35)]


def compare_trades(native, path, load, failures):
    rows = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if not line.startswith("T "):
            continue
        _, name, player, facing, move, position, *values = line.split()
        key = name, int(player), int(facing)
        if key in rows or len(values) != 16:
            raise ValueError(f"Invalid trade row {line}")
        rows[key] = int(move), int(position), [number(bits(float(v))) for v in values]
    roster = {name for name, _, _ in rows}
    if len(roster) != 18 or set(rows) != set(product(roster, range(2), range(2))):
        raise ValueError("Incomplete Gregor trades")
    errors = 0
    filia = load("filia")
    gregor = filia["moves"][172]["tick"]["frame"]["hit"]
    for key, (move, position, row) in rows.items():
        name, _, facing = key
        actor = load(name)
        counter = normal(name, actor, move, position)
        f = response(native, filia, actor, counter, not facing)
        g = response(native, actor, filia, gregor, facing)
        stop = max(f[4], g[4])
        original = [f[0], g[0], f[1], g[1], f[2], -g[2], f[3], g[3], stop, stop, f[5], g[5]]
        actual = row[:4] + row[6:12] + row[14:]
        if original != actual:
            errors += 1
            if len(failures) < 20:
                failures.append(dict(trade=key, actual=actual, original=original))
    return dict(fighters=len(roster), trades=len(rows), reactions=len(rows) * 2, errors=errors)
