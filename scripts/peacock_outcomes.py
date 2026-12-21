"""Generate independent Peacock inputs for compare-roster.py --cases."""
import argparse
import itertools
import json
from pathlib import Path

from filia_inventory import B, D, F, HK, HP, LK, LP, MK, MP, U, mirror


def _setup(opponent, player, right):
    def make(label, category, move, intent, gap, a, d, *, source=118, target=None, meter=500):
        # Both input masks are authored with Peacock on the left. Absolute
        # P1 facing, player order, and meter must agree after the swap.
        pairs = zip(a, d, strict=True)
        if right != (player == 1):
            pairs = ((mirror(x), mirror(y)) for x, y in pairs)
        frames = [[x, y] if player == 1 else [y, x] for x, y in pairs]
        ident = f"peacock.vs-{opponent}.p{player}.extra-{label}.{category}.{'r' if right else 'l'}"
        return dict(id=ident, category=category, character="peacock", opponent=opponent,
                    player=player, facing_right=right, intent=intent, source=source,
                    primary_target=target or move, expected_move=move, requires="", gap=gap,
                    meter=[meter, 500] if player == 1 else [500, meter], frames=frames)

    # Offset the defender's jump by four ticks for j.LK. For the three j.MK
    # selectors, both points jump together and the attack comes on descent.
    for label, key, target in (("j-lk", LK, 135), ("j-mk-b", B | MK, 137),
                               ("j-mk-n", MK, 138), ("j-mk-f", F | MK, 139)):
        light = key == LK
        start, attack = (8, 12) if light else (4, 26)
        owner, dummy = [0] * 145, [0] * 145
        owner[4:8] = dummy[start:start+4] = [U] * 4
        owner[attack] = key
        for intent in ("hit", "block"):
            response = dummy.copy()
            if intent == "block":
                begin = max(start+5, attack)
                response[begin:68] = [F] * (68 - begin)
            yield make(f"{label}-{intent}", "contact", 135 if light else 140, intent,
                       95 if light else 145, owner, response, target=target)

    # Preserve the stationary positive control. Evasion changes only the jump.
    punch = [0] * 145
    punch[4] = HP
    for intent in ("hit", "miss"):
        dummy = [0] * 145
        if intent == "miss":
            dummy[34:38] = [U] * 4
        yield make("s-hp-" + intent, "contact", 125, intent, 1180, punch, dummy)

    # Delay the cancel within the launcher's recovery so the second hit
    # reaches the falling target. No intervening Stand is allowed.
    kick = [0] * 215
    kick[4], kick[55] = MK, HK
    row = make("s-mk-to-s-hk", "cancel", 126, "hit", 95, kick, [0] * len(kick), source=124)
    yield dict(row, source_move=124)

    for label, move, end, size, below in (
        ("fatman", 207, [F, LK | MK], 180, 99),
        ("peacocklaser", 201, [F | LP | MP], 317, 97),
    ):
        command = [0] * 4 + [D, D | F] + end
        command += [0] * (size - len(command))
        control = make(label + "-100", "meter", move, "move", 760, command, [0] * size, source=20, meter=100)
        yield control
        test = make(f"{label}-{below}", "meter", move, "reject", 760, command, [0] * size, source=20, meter=below)
        yield dict(test, control_id=control["id"], control_meter=100)


def generate():
    for setup in itertools.product(("peacock", "filia"), (1, 2), (True, False)):
        yield from _setup(*setup)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    cases = list(generate())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8", newline="\n") as stream:
        for case in cases:
            print(json.dumps(case, separators=(",", ":"), sort_keys=True), file=stream)
    print(f"Wrote {len(cases)} supplemental Peacock trials to {args.out}")


if __name__ == "__main__":
    main()
