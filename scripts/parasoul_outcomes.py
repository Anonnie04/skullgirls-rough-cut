"""Supplemental Parasoul outcomes, separate from the immutable roster survey.

Emit a JSONL file for compare-roster.py --cases. Use a separate --out and
--cache on that command. None of these streams supersedes an earlier attempt.
"""
import argparse
import itertools
import json
from pathlib import Path

from filia_inventory import B, D, F, HK, HP, LK, MK, MP, U, mirror


def _jump(size, start, direction=0):
    frames = [0] * size
    frames[start:start+4] = [U | direction] * 4
    return frames


def _setup(opponent, player, facing_right):
    prefix = f"parasoul.vs-{opponent}.p{player}.extra-"
    suffix = ".r" if facing_right else ".l"

    def make(label, category, source, move, intent, gap, attacker, defender, meter=500):
        # Positions, masks and meter are absolute P1/P2. Author both masks
        # from the viewpoint of a right-facing attacker before swapping slots.
        frames = []
        for a, d in zip(attacker, defender, strict=True):
            if (player == 1) != facing_right:
                a, d = mirror(a), mirror(d)
            frames.append([a, d] if player == 1 else [d, a])
        return dict(id=prefix + label + "." + category + suffix, category=category,
                    character="parasoul", opponent=opponent, player=player,
                    facing_right=facing_right, intent=intent, source=source,
                    primary_target=move, expected_move=move, requires="", gap=gap,
                    meter=[meter, 500] if player == 1 else [500, meter], frames=frames)

    # Vary only the distance for the paired whiff and only the guard for
    # the paired block. Both players are airborne at the first contact.
    for label, mask, move, cross in (("j-mk", MK, 136, False),
                                     ("j-d-mk", D | MK, 141, False),
                                     ("j-b-wk", B | LK, 134, True)):
        attacker = _jump(140, 4, F if cross else 0)
        attacker[24 if cross else 12] = mask
        start = 26 if cross else 9
        defender = _jump(140, start)
        guard = defender.copy()
        # On the crossover the defender has to guard in the other direction.
        guard[start+4:60] = [B if cross else F] * (60 - start - 4)
        gap = 155 if cross else 95
        for intent, distance, response in (("hit", gap, defender), ("block", gap, guard),
                                            ("miss", 600, defender)):
            yield make(label + "-" + intent, "contact", 110, move, intent, distance, attacker, response)

    # Require a hit with the source and another with the heavy follow-up.
    for label, first, follow, source, move in (("j-mp-to-j-hp", MP, HP, 135, 159),
                                              ("j-mk-to-j-hk", MK, HK, 136, 160)):
        # Heavy punch causes a knockdown. Include the victim's full get-up.
        duration = 180 if follow == HP else 149
        attacker = _jump(duration, 4)
        attacker[12], attacker[28] = first, follow
        row = make(label, "cancel", source, move, "hit", 95, attacker, _jump(duration, 9))
        yield dict(row, source_move=source)

    crouch = [0] * 4 + [D] * 106 + [0] * 30
    leap = [0] * 4 + [U | B] * 5 + [0] * 131
    turn = make("crouch-turn", "movement", 21, 25, "move", 155, crouch, leap)
    yield dict(turn, source_move=21)

    # Meter is sampled before the command. The original can enter Phalanx
    # from 99 on this chord. Keep the same at-threshold control for both rows.
    command = [0] * 4 + [D, D | F, F | LK | MK] + [0] * 310
    idle = [0] * len(command)
    control = make("phalanx-100", "meter", 20, 224, "move", 760, command, idle, 100)
    yield control
    for meter, intent in ((99, "move"), (98, "reject")):
        row = make(f"phalanx-{meter}", "meter", 20, 224, intent, 760, command, idle, meter)
        yield dict(row, control_id=control["id"], control_meter=100)


def generate():
    for setup in itertools.product(("parasoul", "filia"), (1, 2), (True, False)):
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
    print(f"Wrote {len(cases)} supplemental cases to {args.out}")


if __name__ == "__main__":
    main()
