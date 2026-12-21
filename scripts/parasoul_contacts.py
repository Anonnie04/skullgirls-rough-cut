"""Parasoul takeoff, contact, recovery and single-edge input controls."""
import argparse
from pathlib import Path

from filia_inventory import LP, MP, HP, LK, MK, HK, B, F, D, U, mirror
from parasoul_followups import SETUPS, _trial
from roster_first_pass import save_rows

GROUPS = ("takeoff", "rectangle", "counter", "otg", "recovery", "guard", "release")


def takeoff():
    for name, direction, source in (("neutral", 0, 69), ("forward", F, 71), ("back", B, 73)):
        for tick in (7, 8, 9):
            buttons = ((LP, 132), (HK, 160)) if tick == 8 else ((LP, 132),)
            for button, move in buttons:
                lead = [0] * 4 + [U | direction] * min(4, tick - 4) + [0] * max(0, tick - 8)
                yield from _trial(f"takeoff-{name}-{tick}-{move}", source, move, move, lead + [button],
                                  category="contact", gap=400, check_source=False)
    for button, move in ((MP, 135), (HP, 159), (LK, 133), (MK, 136), (B | LK, 134), (D | MK, 141)):
        yield from _trial(f"takeoff-normal-{move}", 69, move, move, [0] * 4 + [U] * 4 + [button],
                          category="contact", gap=400, check_source=False)


def _case(setup, label, keys, gap, expected, *, dummy=(), origin=110, source=None,
          intent="move", corner=False, duration=210, category="contact", target=None):
    opponent, player, right = setup
    ident = f"parasoul.vs-{opponent}.p{player}.first-{label}.{category}.{'r' if right else 'l'}"
    frames = []
    for a, b in zip(keys + [0] * (duration - len(keys)), list(dummy) + [0] * (duration - len(dummy)), strict=True):
        if right != (player == 1):
            a, b = mirror(a), mirror(b)
        frames.append([a, b] if player == 1 else [b, a])
    row = dict(id=ident, character="parasoul", opponent=opponent, player=player, category=category,
               facing_right=right, gap=gap, intent=intent, meter=[500, 500], source=source or origin,
               primary_target=target or expected, expected_move=expected, requires="", frames=frames)
    if source is not None:
        row["source_move"] = source
    if corner:
        edge = 3750 - 90 - (gap if player == 1 else 0)
        row["x"] = edge if right == (player == 1) else 3750 - edge
    return row


def generate(groups=GROUPS):
    if "takeoff" in groups:
        yield from takeoff()
    idle = [0] * 4
    sweep = idle + [D | HK]
    for setup in SETUPS:
        if "rectangle" in groups:
            limit = 532 if setup[0] == "parasoul" else 528
            for delta in (-1, 0, 1):
                yield _case(setup, f"jab-edge{delta}", idle + [LP], limit + delta, 112, duration=105,
                            intent="hit" if delta <= 0 else "miss")
        if "counter" in groups:
            for offset in (None, 0, 3, 5):
                jab = idle + [LP]
                startup = [] if offset is None else idle + [0] * offset + [HP]
                label = "jab-neutral" if offset is None else f"counter{offset}"
                yield _case(setup, label, jab, 165, 112, dummy=startup, intent="hit", duration=100)
        if "otg" in groups:
            yield _case(setup, "sweep-alone", sweep + [D] * 67, 95, 131, corner=True, intent="hit")
            for name, key, tick, move in (("cmk", MK, 67, 129), ("cmk", MK, 72, 129), ("clk", LK, 72, 127)):
                yield _case(setup, f"sweep-{name}{tick}", sweep + [D] * (tick - 5) + [D | key],
                            95, move, source=131, intent="hit", corner=True)
        if "recovery" in groups:
            # Do not seed a reaction. The other point's c.HK must put
            # Parasoul on the floor. Only the single button edge varies.
            for tick in (54, 73, 84):
                for name, direction, move in (("forward", F, 457), ("back", B, 461)):
                    keys = [0] * tick + [direction | LP] + [direction] * 6
                    impact = setup[0] == "parasoul" and tick == 54
                    yield _case(setup, f"sweep-{tick}-{name}", keys, 80, move, origin=291 if impact else 298,
                                target=move - (3 if impact else 1), dummy=sweep, duration=185)
        if "guard" in groups:
            for offset in (0, 8, 12, 15):
                keys = [B] * (11 + offset) + [B | LP | MP] + [B] * 15
                stun = (410 if setup[0] == "parasoul" else 408) + int(offset >= 12)
                yield _case(setup, f"block-{offset}", keys, 110, 413, dummy=idle + [LP],
                            origin=stun, target=412, duration=115)
        if "release" in groups:
            # Relative back is charged while holding LP. Forward with no
            # button is a release edge. A held control has no second edge.
            for ticks in (35, 36):
                keys = idle + [LP] * 60 + [LP | B] * ticks + [F]
                yield _case(setup, f"charge-{ticks}", keys, 780, 210, origin=30,
                            category="release", duration=285)
            held = idle + [LP] * 60 + [LP | B] * 36 + [LP | F] + [LP] * 184
            yield _case(setup, "charge-held", held, 780, 30, origin=29, category="release", duration=285)
            for name, button, link in (("l", LK, 198), ("m", MK, 199), ("h", HK, 200)):
                lead = idle + [button] * 60 + [U | button] * 4 + [button] * 4 + [D | button, D | B | button]
                yield _case(setup, "toss-release-" + name, lead + [B], 650, 201, origin=69, target=link,
                            category="release", duration=255)
                yield _case(setup, "toss-held-" + name, lead + [B | button] + [button] * 180, 650, 69,
                            origin=63, category="release", duration=255)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--group", action="append", choices=GROUPS)
    args = parser.parse_args()
    controls = list(generate(args.group or GROUPS))
    save_rows(args.out, controls)
    print(len(controls), "controls,", sum(len(c["frames"]) for c in controls), "frames")


if __name__ == "__main__":
    main()
