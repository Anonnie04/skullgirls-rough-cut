"""Generate bilateral Filia input probes from a skullgirls-foit-dump table."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import subprocess
from pathlib import Path
from typing import TypedDict

from filia_super_cases import super_scenarios

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DUMP = ROOT / "build/parity-release/skullgirls-foit-dump.exe"
DEFAULT_DATA = ROOT / "runtime/data02"

B, F, D, U = 1, 2, 4, 8
LP, MP, HP, LK, MK, HK = 16, 32, 64, 128, 256, 512
IDLE = [0] * 4
JUMP = [U] * 4 + [0] * 4
PP, KK = LP | MP, LK | MK
CLOSE, FAR = 95, 1300


class _Position(TypedDict, total=False):
    x: int
    recovery_source: int


class Scenario(_Position):
    id: str
    category: str
    facing_right: bool
    gap: int
    opponent: str
    meter: list[int]
    source: int
    primary_target: int
    expected_move: int
    requires: str
    frames: list[list[int]]


def load_table(dump: Path = DEFAULT_DUMP, data: Path = DEFAULT_DATA) -> dict:
    return json.loads(subprocess.check_output([dump, data, "filia"]))


def mirror(mask: int) -> int:
    return (mask & ~3) | ((mask & F) >> 1) | ((mask & B) << 1)


def _both(name: str, category: str, source: int, target: int, p1: list[int],
          gap: int = 780, p2: list[int] | None = None):
    """Masks are relative to P1 facing right, even for the second player."""
    p2 = p2 if p2 is not None else [0] * len(p1)
    if len(p1) != len(p2):
        raise ValueError(f"Unpaired input frames for {name}")
    for facing in (True, False):
        frames = [[a, b] if facing else [mirror(a), mirror(b)] for a, b in zip(p1, p2)]
        yield Scenario(id=f"{name}.{category}.{'r' if facing else 'l'}",
                       category=category, facing_right=facing, gap=gap, opponent="filia",
                       source=source, primary_target=target, expected_move=target,
                       requires="", frames=frames, meter=[500, 500])


def _first_contact(move: dict) -> tuple[int, int, int]:
    """Estimate startup from records, treating slot 0x3a=1 as a skipped record.

    This schedules the input only. A trace still needs to show whether the
    strike connected. A hit can be on a conditional variant (e.g. j.MP).
    """
    ticks = 0
    for frame in move["frames"]:
        for record in [frame, *frame["variants"]]:
            if hit := record["hit"]:
                return ticks, hit["stop"], hit["height"]
        skip = any(op == 1 and dest == [1, 0x3A] and src == [0, 0x3F800000]
                   for op, _, src, _, dest in frame["script"])
        if not skip:
            ticks += frame["ticks"]
    raise ValueError(f"No strike found for {move['name']}")


def _guard(frames: list[int], start: int, low: bool = False) -> list[int]:
    # P2 stands on the right. Delay back until just before contact to avoid
    # simply walking out of range. Down-back is stationary.
    return frames[:start] + [F | (D if low else 0)] * (len(frames) - start)


def generate_scenarios(table: dict, include_context: bool = False) -> list[Scenario]:
    """Return reproducible probes, never a claim that an input was accepted."""
    if table["entity_name"].lower() != "filia":
        raise ValueError("The inventory requires a Filia FOIT dump")
    moves = table["moves"]
    lookup = {m["name"]: m["index"] for m in moves}
    output: list[Scenario] = []

    def add(name: str, category: str, source: int, target: int, p1: list[int],
            gap: int = 780, p2: list[int] | None = None, expected: int | None = None,
            requires: str = "", x: int | None = None) -> None:
        if not any(e["target"] == target and _reads_input(e["condition"])
                   for e in moves[source]["transitions"]):
            raise ValueError(f"Missing input link {source} -> {target} for {name}")
        seeded = bool(requires) and category == "recovery"
        if requires and not include_context and not seeded:
            return
        for row in _both(name, category, source, target, p1, gap, p2):
            row["expected_move"] = target if expected is None else expected
            if seeded:
                row["recovery_source"] = source
            else:
                row["requires"] = requires
            if x is not None:
                row["x"] = x if row["facing_right"] else 3750 - x
            output.append(row)

    # Use the names and the trigger on the Normals branch to check all
    # strength assignments, not the order of the move IDs in the file.
    normals = {}
    source = lookup["Normals"]
    buttons = ("lp", "mp", "hp", "lk", "mk", "hk")
    for stance in ("s", "c", "j"):
        for button, animation in enumerate(("Jab", "Strong", "Fierce", "Short", "Fwd", "RH")):
            target = lookup[f"{stance}.{animation}"]
            if not any(e["target"] == target and e["condition"]["steps"][0]["buttons"][button] == 0
                       for e in moves[source]["transitions"]):
                raise ValueError(f"Unknown normal input for {moves[target]['name']}")
            ticks = sum(f["ticks"] for f in moves[target]["frames"])
            pose = D if stance == "c" else 0
            prefix = JUMP if stance == "j" else []
            tail = max(ticks + 12, 56 if stance == "j" else 0)
            lead = IDLE + prefix
            trigger = pose | (LP << button)
            name = f"{stance}-{buttons[button]}"
            normals[target] = (name, lead, trigger)
            add(name, "whiff", source, target, lead + [trigger] + [pose] * tail)
            startup, stop, height = _first_contact(moves[target])
            p1 = lead + [trigger] + [pose] * (tail + stop + 40)
            p2 = lead + [0] * (len(p1) - len(lead))
            add(name, "close", source, target, p1, CLOSE, p2)
            # Air guard begins after takeoff. j.MP can hit on an early
            # loop even when its conditional finisher has no descriptor yet.
            start = len(lead) if stance == "j" else len(lead) + startup - 2
            guard = _guard(p2, start, low=height == 2)
            add(name, "block", source, target, p1, CLOSE, guard)

    def move(name, source, target, masks, expected):
        # A backward walk from 1300 already meets the fully zoomed camera
        # limit. Keep both actors within the flat-floor oracle's bounds.
        gap = 700 if name == "superjump-back" else 780 if "back" in name else FAR
        add(name, "movement", source, target, IDLE + masks + [0] * 74, gap, expected=expected)

    move("crouch", 20, 22, [D] * 36, 22)
    move("run", 36, 37, [F, 0] + [F] * 48, 38)
    for name, key, goal in (("forward", F, 26), ("back", B, 29)):
        move(f"walk-{name}", 20, goal, [key] * 72, 27 if key == F else 29)
        for style, masks in (("tap", [key, 0, key]), ("pp", [key | PP])):
            move(f"dash-{name}-{style}", 20, 32, masks, 36 if key == F else 40)
            move(f"airdash-{name}-{style}", 60, 86 if key == F else 89,
                 JUMP + [0] * 4 + masks, 88 if key == F else 90)
        move(f"airdash-{name}-early", 59, 91 if key == F else 92,
             [U] * 4 + [key | PP], 88 if key == F else 90)
    for name, direction, rise in (("neutral", 0, 59), ("forward", F, 61), ("back", B, 63)):
        jump = [U | direction] * 6
        move(f"jump-{name}", 20, 44, jump, rise)
        move(f"superjump-{name}", 44, 55, [D] + jump, rise + 6)
        move(f"dashjump-{name}", 36, 45, [F | PP] + [F] * 6 + jump, 53)

    for name, key, target in (("forward", 0, 118), ("back", B, 117), ("air", 0, 130)):
        lead = IDLE + (JUMP if target == 130 else [])
        throw = key | LP | LK
        p1 = lead + [throw] + [0] * 156
        p2 = lead + [0] * 157
        add(f"{name}-miss", "throw", 95, target, p1)
        add(f"{name}-grab", "throw", 95, target, p1, CLOSE, p2)
        p2[len(lead) + 9] = LP | LK
        add(f"{name}-tech", "throw", 95, target, p1, CLOSE, p2)
        # Press the other half of the throw one frame into a light attack.
        first = 111 if target == 130 else 97
        kara = lead + [key | LP, throw] + [0] * 155
        add(f"{name}-kara", "throw", first, target + (1 if target == 130 else 2),
            kara, CLOSE, lead + [0] * 157)

    # Add momentum, drift and both walls. x is P1's initial stage
    # coordinate for the right-facing case. The other side mirrors it.
    for name, lead, command, gap, expected, x in (
            ("walk-grab", [F] * 12, LP | LK, 160, 123, None),
            ("dash-grab", [F | PP] + [F] * 11, LP | LK, 250, 123, None),
            ("dash-back-grab", [F | PP] + [F] * 11, B | LP | LK, 250, 122, None),
            ("corner-grab", [], LP | LK, CLOSE, 123, 3480),
            ("corner-back-grab", [], B | LP | LK, CLOSE, 122, 165)):
        add(name, "throw", 95, 117 if command & B else 118,
            IDLE + lead + [command] + [0] * 156, gap, expected=expected, x=x)
    add("drift-grab", "throw", 95, 130,
        IDLE + [U | F] * 4 + [0] * 4 + [LP | LK] + [0] * 156,
        250, IDLE + JUMP + [0] * 157, expected=133)
    for suffix, tick, expected in (("last", 24, 125), ("late", 25, 123)):
        p1 = IDLE + [LP | LK] + [0] * 156
        p2 = [0] * len(p1)
        p2[tick] = LP | LK
        add(f"tech-{suffix}", "throw", 95, 118, p1, CLOSE, p2, expected=expected)

    def motion(name, category, target, command, tail, *, air=False, expected=None, gap=FAR):
        lead = IDLE + (JUMP if air else [])
        p1 = lead + command + [0] * tail
        p2 = lead + [0] * (len(command) + tail) if gap == CLOSE else None
        add(name, category, 60 if air else 20, target, p1, gap, p2, expected)

    for i, strength in enumerate(("l", "m", "h")):
        punch, kick = LP << i, LK << i
        for half in (False, True):
            command = ([B, B | D] if half else []) + [D, D | F, F | punch]
            motion(f"ringlet-{'hcf' if half else 'qcf'}-{strength}", "special",
                   (140 if half else 141) + 2 * i, command, 120, expected=146)
        motion(f"psych-{strength}", "special", 147, [D, D | F, F | kick], 50)
        motion(f"updo-{strength}", "special", 161 + i, [F, D, D | F | punch], 140)
        for air in (False, True):
            motion(f"{'airball' if air else 'hairball'}-{strength}", "special",
                   (151 if air else 148) + i, [D, D | B, B | kick], 145, air=air)
    motion("taunt", "special", 170, [LP, MP, F, MK, 0, MK], 110, gap=780)
    for i, chord in enumerate((MP | MK, HP | HK)):
        motion(f"snapback-{i + 1}", "special", 192 + i * 2, [D, D | F, F | chord], 115,
               expected=196, gap=CLOSE)
        motion(f"snapback-{i + 1}-far", "special", 192 + i * 2, [D, D | F, F | chord], 115,
               expected=196, gap=780)
        for label, gap in (("", CLOSE), ("-far", 780)):
            add(f"snapback-kara-{i + 1}{label}", "special", 147, 193 + i * 2,
                IDLE + [D, D | F, F | (MK << i), chord] + [0] * 115, gap, expected=196)
    for name, target, command in (("fenrir", 182, [F, D, D | F | PP]),
                                  ("gregor", 171, [D, D | B, B | KK]),
                                  ("air-gregor", 176, [D, D | B, B | KK]),
                                  ("tricobezoar", 191, [D, D | B, B | PP])):
        for setup, gap in (("near", CLOSE), ("far", FAR)):
            motion(f"{name}-{setup}", "super", target, command, 310, air=target == 176, gap=gap)

    # Pick timing from an authored attack record. Add a follow-up during
    # hitstop, leaving enough trailing ticks for a visible recovery.
    def follow(first, second, command, label, delay=2, expected=None, gap=CLOSE):
        name, lead, trigger = normals[first]
        startup, _, _ = _first_contact(moves[first])
        p1 = lead + [trigger] + [0] * (startup + delay - len(command)) + command + [0] * 115
        p2 = lead + [0] * (len(p1) - len(lead)) if gap == CLOSE else None
        add(f"{name}-to-{label}", "cancel", first, second, p1, gap, p2, expected)

    for first, second in ((97, 98), (104, 105)):
        follow(first, second, [LP | (D if first == 104 else 0)], "rapid", 5, gap=780)
    for first, second in ((97, 99), (97, 100), (99, 101), (100, 102), (101, 103),
                          (104, 106), (106, 107), (107, 108), (108, 110), (104, 100),
                          (97, 107), (111, 113), (112, 114), (113, 115), (114, 116)):
        label, _, trigger = normals[second]
        follow(first, second, [trigger], label)
    for first in (102, 107):
        for label, direction, second in (("forward", F, 46), ("neutral", 0, 47), ("back", B, 48)):
            follow(first, second, [U | direction], f"jump-{label}", expected=55)
    for first in (97, 104, 102, 110):
        follow(first, 141, [D, D | F, F | LP], "ringlet", expected=146)
        follow(first, 161, [F, D, D | F | LP], "updo")
    for first in (111, 112):
        follow(first, 86, [PP], "airdash", expected=88)
        follow(first, 151, [D, D | B, B | LK], "airball")
    for first in range(111, 117):
        name, lead, trigger = normals[first]
        for label, direction, link, gap in (("forward", F, 86, FAR), ("back", B, 89, 780)):
            for method, masks in (("pp", [direction | PP]), ("tap", [direction, 0, direction])):
                p1 = lead + [trigger] + [0] * (9 - len(masks)) + masks + [0] * 83
                add(f"{name}-to-airdash-{label}-{method}", "cancel", first, link, p1,
                    gap, expected=88 if direction == F else 90)
    for label, gap, target in (("hit", CLOSE, 158), ("guard", CLOSE, 159), ("miss", FAR, 160)):
        lead = IDLE + JUMP
        p1 = lead + [D, D | B, B | LK] + [0] * 36 + [PP, 0] * 16 + [0] * 75
        p2 = None if gap == FAR else lead + [F if label == "guard" else 0] * (len(p1) - len(lead))
        add(f"airball-{label}-to-dash", "cancel", 157, target, p1, gap, p2, 88)

    # Sweep, tech roll requests and launcher recovery. The target is the
    # initiator's move. A successful roll is a separate outcome on player 2.
    for label, target, trigger in (("sweep", 110, D | HK), ("launcher", 102, HP)):
        for suffix, direction in (("idle", 0), ("forward", B), ("back", F)):
            p1 = IDLE + [trigger] + [0] * 195
            p2 = [0] * len(p1)
            if direction:
                p2[40:120] = [direction | LP, direction] * 40
            add(f"{label}-{suffix}", "knockdown", 95, target, p1, CLOSE, p2)

    # Reverse the attacking side to exercise Filia's own defense.
    for stance, attack, key, pre, stun, push in (("s", 97, LP, 360, 373, 379),
                                                ("c", 106, D | LK, 365, 382, 388),
                                                ("j", 111, LP, 369, 391, 394)):
        startup, stop, _ = _first_contact(moves[attack])
        lead = IDLE + (JUMP if stance == "j" else [])
        p2 = lead + [key] + [0] * 110
        guard = B | (D if stance == "c" else 0)
        p1 = lead + [0] * (startup - 2) + [guard] * (113 - startup)
        add(f"{stance}-guard", "defense", 60 if stance == "j" else 20, pre, p1, CLOSE, p2)
        p1[len(lead) + startup + stop + 1] |= PP
        add(f"{stance}-pushblock", "defense", stun, push, p1, CLOSE, p2, expected=push + 1)
    move("dash-after-backdash", 40, 33, [B | PP] + [0] * 12 + [PP], 36)
    for name, key, target in (("forward", F, 34), ("back", B, 35)):
        move(f"dash-{name}-lenient", 97, target, [LP, key | MP | HP], 36 if key == F else 40)

    # The sweep and jumping heavy kick both land their victim on tick
    # 50, in opposite orientations. Use one button edge so a tech input
    # left pending until wake-up would be visible as an unwanted jab.
    for name, lead, trigger, impact, branch in (("sweep", IDLE, D | HK, 258, 421),
                                                ("air", IDLE + JUMP, HK, 244, 429)):
        for timing, tick, shift in (("early", 42, 0), ("late", 58, 2)):
            source = impact if timing == "early" else impact + 7
            for label, direction, offset in (("forward", F, 0), ("back", B, 4)):
                p1 = lead + [0] * (145 - len(lead))
                p1[tick] = direction | LP
                p2 = lead + [trigger] + [0] * (144 - len(lead))
                add(f"{name}-tech-{label}-{timing}", "recovery", source,
                    branch + offset + shift, p1, CLOSE, p2, expected=branch + offset + 3)
    lead = IDLE + JUMP
    add("guard-to-airdash", "defense", 369, 87, lead + [B, B, PP] + [0] * 90,
        CLOSE, lead + [LP] + [0] * 92, expected=88)

    # Complete the motion with a release. The first button press has
    # already finished its normal, or is part of an aerial cancel.
    for i, strength in enumerate(("l", "m", "h")):
        punch, kick = LP << i, LK << i
        for name, target, held, motion_keys, gap in (
                ("ringlet", 141 + 2 * i, punch, [D, D | F, F], FAR),
                ("ringlet-hcf", 140 + 2 * i, punch, [B, B | D, D, D | F, F], FAR),
                ("updo", 161 + i, punch, [F, D, D | F], 780),
                ("psych", 147, kick, [D, D | F, F], 780),
                ("hairball", 148 + i, kick, [D, D | B, B], 650)):
            p1 = IDLE + [held] * 71 + [held | mask for mask in motion_keys[:-1]]
            p1 += [motion_keys[-1]] + [0] * 140
            # The heavy punch shifts the camera before the Ringlet.
            # Supply its origin so the comparison follows both actors.
            add(f"{name}-{strength}", "release", 20, target, p1, gap,
                expected=146 if target < 147 else target,
                x=1200 if punch == HP and target < 147 else None)
        p1 = IDLE + JUMP + [kick, D | kick, D | B | kick, B] + [0] * 140
        add(f"airball-{strength}", "release", 112 + i * 2, 151 + i, p1, FAR)

    # Leave pre-block while a strike is starting. Releasing down and
    # back together can visit standing PostBlock from crouching guard.
    for label, trigger, lead, guard, release, source, target in (
            ("s", HP, IDLE, B, 0, 360, 363),
            ("c", HP, IDLE, B | D, D, 365, 368),
            ("c-to-s", HP, IDLE, B | D, 0, 360, 363),
            ("j", LP, IDLE + JUMP, B, 0, 369, 372)):
        p1 = lead + [0, guard, guard] + [release] * 122
        p2 = lead + [trigger] + [0] * 124
        add(f"{label}-guard-release", "defense", source, target, p1, 250, p2)
    add("guard-high-to-low", "defense", 365, 382,
        IDLE + [0, B, B] + [B | D] * 112, CLOSE, IDLE + [HP] + [0] * 114, expected=386)
    # Grounded pre-block, touchdown contact and air stun ending on
    # the floor follow different branches of the guard state machine.
    for label, tick, trigger, source, target, expected in (
            ("preblock", 49, LP, 365, 382, 386),
            ("impact", 39, HP, 349, 366, 366),
            ("stun", 42, LP, 349, 366, 366)):
        p1 = IDLE + JUMP + [0] * 26 + [B | D] * 90
        p2 = [0] * tick + [trigger] + [0] * (len(p1) - tick - 1)
        add(f"guard-land-{label}", "defense", source, target, p1, CLOSE, p2, expected)
    add("crouch-turn", "movement", 21, 25, IDLE + [D] * 106 + [0] * 30,
        250, IDLE + [U | B] * 5 + [0] * 131)
    add("walk-back-to-forward", "movement", 30, 31, IDLE + [B] * 16 + [F] * 20 + [0] * 33)

    output.extend(super_scenarios(table))
    _context_cases(add)
    if len({row["id"] for row in output}) != len(output):
        raise ValueError("Duplicate scenario ID")
    return output


def _context_cases(add):
    # Recovery cases start at a specific dispatcher before its first record.
    # The team and intro cases require separate match setup.
    for hit, branch, condition in ((209, 403, "IPS or undizzy burst available"),
                                   (323, 404, "safe burst available")):
        for name, button in (("punch", LP), ("kick", LK)):
            for prefix, gap in (("", FAR), ("near-", 110)):
                add(f"{prefix}burst-{branch}-{name}", "recovery", hit, branch, [button] + [0] * 100,
                    gap, expected=406, requires=condition)
    for label, base, sources in (("facedown", 421, (243, 260, 265, 270)),
                                 ("faceup", 429, (239, 246, 251, 257))):
        for orientation, key, offset in (("forward", F, 0), ("back", B, 4)):
            for i, timing in enumerate(("early", "assist", "late", "revive")):
                desired = base + offset
                add(f"roll-{label}-{orientation}-{timing}", "recovery", sources[i], desired + i,
                    [key | (0 if i == 3 else LP)] + [0] * 90, FAR, expected=desired + 3,
                    requires=f"{label} knockdown in move {sources[i]} with {timing} tech enabled")
    add("guard-airdash", "recovery", 369, 87, [PP] + [0] * 80, FAR,
        expected=88, requires="air guard with remaining air dash")

    def team(name, source, target, masks, setup):
        add(name, "team", source, target, IDLE + masks + [0] * 180, CLOSE, requires=setup)

    for slot, chord in enumerate((MP | MK, HP | HK)):
        team(f"tag-{slot + 1}", 20, 459 + slot, [chord], f"available reserve {slot + 1}")
        team(f"stunt-double-{slot + 1}", 467, 477, [F | chord],
             f"point in blockstun and Filia as reserve {slot + 1}")
    for slot, chords in enumerate(((LP | MK, MP | LK, HP | LK), (MP | HK, HP | MK, LP | HK))):
        for variant, chord in enumerate(chords):
            setup = f"Filia as available reserve {slot + 1}"
            team(f"assist-{slot + 1}-{variant}", 467, 470 + slot, [chord], setup)
            team(f"assist-{slot + 1}-{variant}-kara", 467, 472, [chord & 112, chord], setup)
    for name, target, masks in (("gregor", 479, [D, D | B, B | KK]),
                                ("fenrir", 481, [F, D, D | F | PP]),
                                ("tricobezoar", 483, [D, D | B, B | PP])):
        team(f"dhc-{name}", 467, target, masks, "point in a cancellable super with Filia next")
    for name, button, target in (("hat", HP, 523), ("trip", LP, 525), ("bow", MP, 527)):
        add(name, "intro", 518, target, [button] * 18 + [0] * 200,
            requires="pre-round intro choice")


def _reads_input(condition: dict) -> bool:
    """A wildcard plus script predicates alone does not define a command."""
    return any(step and (step["directions"][0] != 9 or any(b != 10 for b in step["buttons"]))
               for step in [*condition["steps"], condition["reject"]])


# These incoming links have direction/button tests, but represent a state
# change inside another action or require a capability the fixture lacks.
INDIRECT = {
    21: "Crouch after a tech recovery",
    23: "Release down after crouching",
    25: "Facing changes while crouching",
    28: "Stop walking forward",
    31: "Stop walking back",
    36: "Forward branch of the dash input, also reachable after a roll",
    39: "Release forward during a run",
    40: "Backward branch of the dash input",
    95: "Dispatch to a normal or throw",
    363: "Release standing guard",
    366: "Crouch during guard",
    368: "Release crouching guard",
    372: "Release air guard",
    382: "Crouch blockstun after contact",
    386: "Crouch during a blocked hit",
}


def _shape(condition: dict) -> str:
    """List authored inputs oldest first, omitting state predicates."""
    def step(s):
        directions = "".join("632147895*."[d] for d in s["directions"] if d != 10)
        buttons = ",".join(f"{i}={v}" for i, v in enumerate(s["buttons"]) if v != 10)
        return (("!" if s["invert"] else "") + directions
                + (f"[{buttons}]" if buttons else "") + (f"~{s['hold']}" if s["hold"] else ""))
    motion = " ".join(step(s) for s in reversed(condition["steps"]))
    return motion + (f" reject {step(condition['reject'])}" if condition["reject"] else "")


def named_assists(table: dict) -> list[dict]:
    """Identify each named reserve action without inventing a player input."""
    # The pinned Filia FOIT header and move 458 share the same order.
    # Multiple input patterns can name the same assist. Use the first
    # matching ordinal and verify every additional alias has the same target.
    entries = []
    for family, strong, step in (("Hairball", 150, 1), ("Updo", 163, 1), ("RingletSpike", 145, 2)):
        for i, strength in enumerate("HML"):
            entries += [(f"Filia_{family}_Assist{strength}", strong - i * step)] * 2
    entries += [("Filia_RingletPsych", 147)] * 2
    entries += [("DashBack", 40), ("DashFwd", 36)]
    entries += [("Filia_Throw_Back_Info", 117)] * 3
    entries += [("Filia_Throw_Info", 118)] * 3
    entries.append(("Filia_Taunt_Info", 169))
    for i, button in enumerate(("LP", "LK", "MP", "MK", "HP", "HK")):
        # Rapid jabs 98 and 105 are not separate assist choices.
        offset = i + int(i != 0)
        entries.extend(((f"Filia_c{button}", 104 + offset), (f"Filia_s{button}", 97 + offset)))
    source = table["moves"][458]
    links = source["transitions"]
    if source["name"] != "Assist_Called_DoAction" or len(links) != len(entries):
        raise ValueError("Unknown Filia reserve dispatcher")
    by_name = {}
    for ordinal, (name, target) in enumerate(entries):
        if links[ordinal]["target"] != target:
            raise ValueError(f"Unexpected target for {name} at ordinal {ordinal}")
        item = by_name.setdefault(name, dict(name=name, source=458, target=target, ordinal=ordinal,
                                             ordinals=[]))
        item["ordinals"].append(ordinal)
    return list(by_name.values())


def build_inventory(table: dict) -> dict:
    """Separate authored links, generated probes and gated cases. No replay here."""
    rows = generate_scenarios(table, include_context=True)
    assists = {item["target"]: item for item in named_assists(table)}
    probes = defaultdict(list)
    for row in rows:
        probes[row["primary_target"]].append(row)
    incoming = defaultdict(list)
    checks = Counter()
    variant_sources = {}
    for move in table["moves"]:
        i = move["index"]
        for link in move["transitions"]:
            condition = link["condition"]
            if _reads_input(condition):
                checks["input_links"] += 1
                incoming[link["target"]].append((i, _shape(condition)))
            else:
                checks["state_links"] += 1
        variants = [v["condition"] for frame in move["frames"] for v in frame["variants"]]
        if tick := move["tick"]:
            variants.append(tick["condition"])
            variants.extend(v["condition"] for v in tick["frame"]["variants"])
        inputs = [c for c in variants if _reads_input(c)]
        if inputs:
            variant_sources[i] = len(inputs)
    destinations = []
    for target, links in sorted(incoming.items()):
        cases = probes[target]
        note = ""
        if any(not r["requires"] for r in cases):
            status = "generated"
        elif cases:
            status = "needs_setup"
            note = ", ".join(sorted({r["requires"] for r in cases}))
        elif target in INDIRECT:
            status, note = "indirect", INDIRECT[target]
        elif target == 56 and table["initial"][0x7C] == 0:
            status, note = "disabled", "No air jumps in Filia's starting state"
        elif target in assists:
            assist = assists[target]
            status = "configured_assist"
            note = f"{assist['name']} uses header ordinal {assist['ordinal']} from move 458"
        else:
            status = "unmapped"
        destinations.append(dict(target=target, name=table["moves"][target]["name"],
                                 status=status, note=note, link_count=len(links),
                                 sources=sorted({source for source, _ in links}),
                                 input_shapes=sorted({motion for _, motion in links}),
                                 scenario_ids=[r["id"] for r in cases],
                                 configured_assist=assists.get(target)))
    children = [m for t in table["children"] for m in t["moves"]]
    return {
        "entity": table["entity_name"],
        "root_moves": len(table["moves"]),
        "root_records": sum(len(m["frames"]) for m in table["moves"]),
        **checks, "input_destinations": len(destinations),
        "other_moves": [m["index"] for m in table["moves"] if m["index"] not in incoming],
        "input_checks_inside_moves": variant_sources,
        "child_tables": len(table["children"]), "child_moves": len(children),
        "child_records": sum(len(m["frames"]) for m in children),
        "child_input_links": sum(_reads_input(e["condition"]) for m in children for e in m["transitions"]),
        "destination_counts": dict(Counter(d["status"] for d in destinations)),
        "probe_counts": dict(Counter(r["category"] for r in rows)),
        "default_probes": sum(not r["requires"] for r in rows),
        "setup_probes": sum(bool(r["requires"]) for r in rows),
        "named_assist_count": len(assists),
        "named_assist_probes": 2 * len(assists),
        "destinations": destinations,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dump", type=Path, default=DEFAULT_DUMP)
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--category", action="append")
    parser.add_argument("--include-context", action="store_true",
                        help="Include cases requiring a team, intro, or recovery setup")
    parser.add_argument("--inventory", type=Path, help="Write the complete static coverage inventory")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    table = load_table(args.dump, args.data)
    if args.inventory:
        args.inventory.parent.mkdir(parents=True, exist_ok=True)
        report = build_inventory(table)
        args.inventory.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    rows = generate_scenarios(table, args.include_context)
    if args.category:
        unknown = set(args.category).difference(r["category"] for r in rows)
        if unknown:
            parser.error(f"Unknown or excluded categories {sorted(unknown)}")
        rows = [r for r in rows if r["category"] in args.category]
    result = "".join(json.dumps(row, separators=(",", ":")) + "\n" for row in rows)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
