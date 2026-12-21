"""Compare an existing Hunger manager on point and in reserve during a held opponent state."""

from itertools import product
import sys

from roster_hunger import FIELDS, Manager, compare, run


def trials():
    for side, right, hit, gauge, teeth, point in product(
        range(2), range(2), range(2), (0, 222, 444, 777, 999, 1000), range(2), range(2)
    ):
        key = f"p{side+1}.{'r' if right else 'l'}.{'hit' if hit else 'stand'}.{gauge}.{teeth}"
        yield f"{key}.{'point' if point else 'reserve'}", side, right, gauge, teeth, 5, point, hit


def generate(oracle, rows):
    table = oracle.table("umbrella")
    table.supported = range(len(table.moves))
    reaction, = (m for m in table.moves if m["name"] == "s.Hit")
    if 652002700 not in reaction["categories"]:
        raise ValueError("Missing opponent hit category")
    result = {}
    for key, side, right, gauge, teeth, count, point, hit in rows:
        manager = Manager(oracle, side, right, 444, 0)
        # A reserve that has never entered has no manager. This probe
        # starts after a real manager has published the ordinary tier.
        if manager.advance_tick()[3] != 3:
            raise ValueError("Hunger manager did not initialize")
        if hit:
            opponent = manager.opponent
            opponent.current = reaction["index"]
            opponent.move = reaction
            oracle.native.put(opponent.actor + 0x2EC, "I", table.prepare(opponent.current))
            opponent.set(0x27, opponent.current)
        manager.owner.set(0x1B, point)
        manager.owner.set(0x6A, gauge)
        manager.owner.set(0x64, teeth)
        result[key] = [manager.advance_tick() for _ in range(count)]
    return result


def check(item, expected, host):
    key, _, _, gauge, _, _, point, hit = item
    if gauge == 1000 and hit:
        tier = 3 if point else 1
        if expected[0][3] != tier:
            raise ValueError(f"Missing selected tier in {key}")
    first = None
    for tick, (row, actual) in enumerate(zip(expected, host, strict=True)):
        diff = {k: [x, y] for k, x, y in zip(FIELDS, row, actual, strict=True)
                if not compare.filia.equal(x, y)}
        if diff and first is None:
            first = dict(tick=tick, differences=diff)
    return dict(first=first, initial_tier=expected[0][3], final_gauge=expected[-1][2])


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:], __doc__, __file__, "--reserve-hunger-trace", list(trials()), generate, check))

