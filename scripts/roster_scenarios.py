"""Create paired input streams from the installed fighter's FOIT entries."""

from __future__ import annotations

from collections import defaultdict
import re
import struct

from filia_inventory import (B, F, D, U, LP, MP, HP, LK, MK, HK, PP, KK, CLOSE, FAR,
                             IDLE, JUMP, _first_contact, _reads_input, mirror)
from roster_inventory import CHARACTERS, VERIFIED_OPPONENTS

DIRECTIONS = (F, D | F, D, D | B, B, U | B, U, U | F, 0, 0)
BUTTONS = ("lp", "mp", "hp", "lk", "mk", "hk")


def _visible(moves, index):
    """Immediate records set slot 0x3a, then advance without a display tick."""
    seen = set()
    while index not in seen:
        seen.add(index)
        move = moves[index]
        if not all(any(op == 1 and dst == [1, 0x3a] and src == [0, 0x3f800000]
                       for op, _, src, _, dst in frame["script"]) for frame in move["frames"]):
            break
        index = move["successor"]
    return index


def _label(name):
    return re.sub("[^a-z0-9]+", "-", name.lower()).strip("-")


def _press(step):
    """Select one ordered direction and the requested physical chord."""
    direction = 0 if step["invert"] else DIRECTIONS[step["directions"][0]]
    if step["invert"] and 8 in step["directions"]:
        direction = next(DIRECTIONS[d] for d in range(8) if d not in step["directions"])
    keys = direction
    for i, state in enumerate(step["buttons"][:6]):
        if state in (0, 2, 3):
            keys |= LP << i
    # Aggregate slots count simultaneous transitions, not held modifiers.
    for i, state in enumerate(step["buttons"][6:12]):
        if state not in (0, 2, 3):
            continue
        base = LP if i % 2 else LK
        for button in (base, base << 1, base << 2):
            if (keys & (base * 7)).bit_count() >= i // 2 + 1:
                break
            keys |= button
    return keys


def _stream(condition):
    masks = []
    for step in reversed(condition["steps"]):
        mask = _press(step)
        if masks and masks[-1] & mask & ~15:
            masks.append(0)  # consecutive edges need a button-up tick
        masks.extend([mask] * (step["hold"] + 1))
    return masks


def _threshold(condition):
    for step in condition["steps"]:
        for op, comparison, left, _, right in step["tests"]:
            if comparison and op == 19 and left == [1, 0x42] and right[0] == 0:
                return int(struct.unpack("<f", struct.pack("<I", right[1]))[0])
    return 0


def generate_scenarios(table, opponents=None, players=(1, 2), *, include_extra=True,
                       include_context=False, include_crossings=False, include_meter_paths=False):
    """Use absolute P1/P2 order, with `player` identifying the actor under test."""
    slug = table["entity_name"].lower()
    allowed = (slug, *VERIFIED_OPPONENTS)
    opponents = allowed if opponents is None else tuple(opponents)
    players = tuple(players)
    if slug not in CHARACTERS or not opponents or not set(opponents).issubset(allowed):
        raise ValueError(f"Unverified matchup for {slug}: {opponents}")
    if not players or not set(players).issubset((1, 2)):
        raise ValueError("Select player 1 or 2")
    moves = table["moves"]
    lookup = {m["name"]: m["index"] for m in moves}
    stand = lookup["Stand"]
    normals = lookup["Normals"]
    links = defaultdict(dict)
    for move in moves:
        for edge in move["transitions"]:
            if _reads_input(edge["condition"]):
                links[move["index"]].setdefault(edge["target"], edge["condition"])
    output = []

    def add(name, category, source, target, masks, *, gap=780, dummy=None, expected=None,
            intent="move", x=None, meter=500, requires="", control=None, only=None, **metadata):
        source = lookup[source] if isinstance(source, str) else source
        target = lookup[target] if isinstance(target, str) else target
        if target not in links[source] and not (source == target == stand):
            raise ValueError(f"Missing {slug} input link {source} -> {target} in {name}")
        if expected is None:
            expected = target
        expected = lookup[expected] if isinstance(expected, str) else expected
        expected = _visible(moves, expected)
        if dummy is None:
            dummy = [0] * len(masks)
        if len(dummy) != len(masks):
            raise ValueError(f"Unpaired input in {name}")
        for opponent in opponents:
            if only is not None and opponent != only:
                continue
            for player in players:
                side = player == 1
                for right in (True, False):
                    actor_right = right == side
                    inputs = [[a, b] if side else [b, a] for a, b in zip(masks, dummy)]
                    if not actor_right:
                        inputs = [[mirror(a), mirror(b)] for a, b in inputs]
                    case_id = f"{slug}.vs-{opponent}.p{player}.{name}.{category}.{'r' if right else 'l'}"
                    row = dict(id=case_id, character=slug, opponent=opponent, player=player,
                               category=category, facing_right=right, gap=gap, intent=intent,
                               meter=[meter, 500] if side else [500, meter], source=source,
                               primary_target=target, expected_move=expected, requires=requires,
                               frames=inputs, **metadata)
                    if control:
                        row["control_id"] = case_id.replace(f".{name}.{category}.", f".{control}.")
                    if x is not None:
                        # x is the actor's initial coordinate when facing right.
                        first = x if side else x + gap
                        row["x"] = first if actor_right else 3750 - first
                    output.append(row)

    def movement(label, target, keys, expected=None, source=stand, gap=780):
        add(label, "movement", source, target, IDLE + keys + [0] * 78, gap=gap, expected=expected)

    movement("idle", "Stand", [0] * 36)
    movement("crouch", "Crouching", [D] * 40)
    for suffix, key, tag in (("forward", F, "Fwd"), ("back", B, "Back")):
        gap = FAR if key == F else 700
        movement(f"walk-{suffix}", f"Walk{tag}", [key] * 68, f"Walk{tag}_Loop", gap=gap)
        for method, keys in (("tap", [key, 0, key]), ("pp", [key | PP])):
            movement(f"dash-{suffix}-{method}", "DashBranch", keys, f"Dash{tag}", gap=gap)
            air = "AirDash" if key == F else "AirBackdash"
            if air in lookup and table["initial"][0x7D]:
                source = next(n for n in ("JumpRise_Loop_N", "JumpFall", "JumpFall_Loop")
                              if n in lookup and lookup[air] in links[lookup[n]])
                lead = JUMP + [0] * (4 if "Rise" in source else 20)
                movement(f"airdash-{suffix}-{method}", air, lead + keys, air + "_ForReal", source, gap)
    for name, key, suffix in (("neutral", 0, "N"), ("forward", F, "F"), ("back", B, "B")):
        gap = 700 if key == B else FAR
        rise = [U | key] * 6
        movement(f"jump-{name}", "JumpStart", rise, f"JumpRise_{suffix}", gap=gap)
        sj = f"SuperJumpRise_{suffix}"
        movement(f"superjump-{name}", "SuperJump_Start", [D] + rise,
                 sj if sj in lookup else f"DoubleJumpRise_{suffix}", "JumpStart", gap)
        if "DoubleJump_Start" in lookup and table["initial"][0x7C]:
            movement(f"doublejump-{name}", "DoubleJump_Start", JUMP + [0] * 4 + rise,
                     f"DoubleJumpRise_{suffix}", "JumpRise_N", gap)
    add("crouch-turn", "movement", "Crouch", "TurnCrouching",
        IDLE + [D] * 106 + [0] * 30, gap=250, dummy=IDLE + [U | B] * 5 + [0] * 131)

    # Use the actual Normal dispatcher's buttons. This covers both Jab/Short
    # and WP/WK naming, plus directional attacks and positional variants.
    attacks = {}
    for target, condition in links[normals].items():
        name = moves[target]["name"]
        if "Throw" in name:
            continue
        step = condition["steps"][0]
        button, = [i for i, state in enumerate(step["buttons"][:6]) if state == 0]
        trigger = _press(step)
        stance = name[0]
        air = stance == "j"
        command = (trigger & 15) != (D if stance == "c" else 0)
        label = _label(name) if command else f"{stance}-{BUTTONS[button]}"
        expected = _visible(moves, target)
        if slug == "beowulf" and name in ("j.HP", "s.HP"):
            expected = lookup[name + "_Chair"]
        lead = IDLE + (JUMP if air else [])
        state = D if stance == "c" else 0
        try:
            startup, stop, height = _first_contact(moves[expected])
        except ValueError:
            # Some descriptors come from a tick override, child or later
            # move. Begin guarding on the first input in that case.
            startup, stop, height = 0, 14, 3
        duration = sum(f["ticks"] for f in moves[expected]["frames"])
        tail = max(duration + 16, 62 if air else 42)
        masks = lead + [trigger] + [state] * tail
        add(label, "whiff", normals, target, masks, gap=FAR, expected=expected, intent="miss")
        masks += [state] * (stop + 46)
        dummy = lead + [0] * (len(masks) - len(lead))
        add(label, "close", normals, target, masks, gap=CLOSE, dummy=dummy, expected=expected, intent="hit")
        start = len(lead) + (0 if air else max(0, startup - 2))
        guard = dummy[:start] + [F | (D if height == 2 else 0)] * (len(masks) - start)
        add(label, "block", normals, target, masks, gap=CLOSE, dummy=guard, expected=expected, intent="block")
        if not command:
            attacks[label] = (target, expected, lead, trigger, startup)
    if len(attacks) != 18:
        raise ValueError(f"Unexpected {slug} normal set {attacks.keys()}")

    for label, stance, key, direction in (("forward", "s", 0, "_Fwd"), ("back", "s", B, "_Back"),
                                          ("air", "j", 0, "")):
        lead = IDLE + (JUMP if stance == "j" else [])
        masks = lead + [key | LP | LK] + [0] * 164
        target = lookup[stance + ".Throw" + direction]
        success = stance + ".ThrowSuccess"
        if success not in lookup:
            success = stance + ".ThrowToGrabMode" if slug == "beowulf" else success + direction
        add(label + "-miss", "throw", normals, target, masks, intent="miss")
        dummy = lead + [0] * 165
        add(label + "-grab", "throw", normals, target, masks, gap=CLOSE, dummy=dummy,
            expected=success, intent="throw")
        dummy[len(lead) + 9] = LP | LK
        add(label + "-tech", "throw", normals, target, masks, gap=CLOSE, dummy=dummy,
            expected=stance + ".ThrowTeched", intent="tech")

    _commands(add, slug, moves, lookup, links)
    if include_extra:
        _meter(add, moves, lookup, links)
        _cancels(add, slug, links, attacks)
        _followups(add, slug, lookup, links)
        _additional_contacts(add, slug, moves, lookup, links)
    if include_crossings:
        # Let the actor finish entering Crouch, then cross the actor's X
        # coordinate during the jump, before the landing push-box test.
        add("delayed-crouch-turn", "movement", "Crouch", "TurnCrouching",
            IDLE + [D] * 106 + [0] * 30, gap=158, dummy=[0] * 42 + [U | B] * 6 + [0] * 92)
    if include_meter_paths:
        _meter_paths(add, slug, moves, lookup, links)
    if include_context:
        _context(add, moves, lookup, links)
    if len({row["id"] for row in output}) != len(output):
        raise ValueError(f"Duplicate {slug} scenario")
    return output


def _commands(add, slug, moves, lookup, links):
    """Use the first ordered command on each reachable Stand destination."""
    source = lookup["Stand"]
    for target, condition in links[source].items():
        if not lookup["Normals"] < target < lookup["Hit_To_Stand"]:
            continue
        name = moves[target]["name"]
        if "Throw" in name or "Taunt_Kara" in name:
            continue
        air = name.startswith("j.")
        lead = IDLE + (JUMP if air else [])
        motion = _stream(condition)
        threshold = _threshold(condition)
        super_move = threshold > 0 and "SnapOut" not in name
        category = "super" if super_move else "special"
        tail = 310 if super_move else 155
        gap = 400 if slug == "parasoul" and "TearToss" in name else 780
        label = _label(name)
        add(label, category, source, target, lead + motion + [0] * tail, gap=gap)
        if name.startswith(("s.TearToss_", "j.TearToss_", "s.ItemDrop_")):
            # Tap, release in flight and hold past the default countdown.
            for release in ((23, 80) if slug == "parasoul" else (72, 185)):
                held = [motion[-1] & ~15] * (release - 1)
                add(f"{label}-hold-{release}", "projectile", source, target,
                    lead + motion + held + [0] * tail, gap=gap)
        if name == "s.Phalanx":
            for start in (1600, 3100):
                add(f"brigade-{start}", "corner", source, target, lead + motion + [0] * tail,
                    gap=400, x=start, intent="hit")
        if (not air and not super_move and len(motion) >= 2 and
                any(state == 2 for state in condition["steps"][0]["buttons"][:6])):
            hold = motion[-1] & ~15
            release = [hold] * 90 + [hold | direction for direction in motion[:-1]] + [motion[-1] & 15]
            add(label, "release", source, target, lead + release + [0] * tail, gap=gap)


def _meter_commands(moves, lookup, links):
    source = lookup["Stand"]
    for target, condition in links[source].items():
        if not lookup["Normals"] < target < lookup["Hit_To_Stand"]:
            continue
        threshold = _threshold(condition)
        name = moves[target]["name"]
        if not 0 < threshold <= 500 or "Throw" in name or "SnapOut" in name:
            continue
        label = _label(name)
        lead = IDLE + (JUMP if name.startswith("j.") else [])
        yield source, target, label, threshold, lead + _stream(condition)


def _meter(add, moves, lookup, links):
    """Compare the same authored super command at and below its meter check."""
    for source, target, label, threshold, motion in _meter_commands(moves, lookup, links):
        masks = motion + [0] * 310
        if threshold < 500:
            add(label + "-min", "meter", source, target, masks, meter=threshold)
            control = label + "-min.meter"
        else:
            control = label + ".super"
        add(label + "-below", "meter", source, target, masks, meter=threshold - 1,
            intent="reject", control=control)


def _meter_paths(add, slug, moves, lookup, links):
    """Bounded command selection only. The full-duration probes above remain separate."""
    for source, target, label, threshold, motion in _meter_commands(moves, lookup, links):
        # Inspect the command edge and three subsequent real ticks, including
        # delayed meter gained by a fallback action before the next selector.
        masks = motion + [0] * 3
        control = label + "-threshold.meter-path"
        add(label + "-threshold", "meter-path", source, target, masks, meter=threshold)
        add(label + "-zero", "meter-path", source, target, masks, meter=0,
            intent="reject", control=control, control_meter=threshold)
        name = moves[target]["name"]
        if (slug, name) not in {("parasoul", "s.Phalanx"), ("peacock", "s.PeacockLaser"),
                                ("peacock", "s.FatMan")}:
            continue
        # Original selector paths from 99 use s.WK (+1 capped at 100),
        # s.BangFlag (+2.5) or s.LittleBoy_L_ForReal (+2.5). Only the last
        # one has a visible tick before entering its super.
        metadata = {"source_move": lookup["s.LittleBoy_L_ForReal"]} if name == "s.FatMan" else {}
        add(label + "-gain", "meter-path", source, target, masks, meter=threshold - 1,
            control=control, control_meter=threshold, **metadata)
        add(label + "-short", "meter-path", source, target, masks,
            meter=threshold - (2 if slug == "parasoul" else 3), intent="reject",
            control=control, control_meter=threshold)


def _cancels(add, slug, links, attacks):
    # Conditioned on the first move connecting. Request the second input
    # inside stop, then require another hit after entering the destination.
    for stance in ("s", "c", "j"):
        for first, second in (("lp", "mp"), ("lk", "mk"), ("mp", "hp"), ("mk", "hk")):
            a = f"{stance}-{first}"
            b = f"{stance}-{second}"
            _, source, lead, command, startup = attacks[a]
            target, expected, _, follow, _ = attacks[b]
            if target not in links[source] or not startup:
                continue
            masks = lead + [command] + [D if stance == "c" else 0] * (startup + 1)
            masks += [follow] + [0] * 120
            dummy = lead + [0] * (len(masks) - len(lead))
            add(f"{a}-to-{b}", "cancel", source, target, masks, gap=CLOSE, dummy=dummy,
                intent="hit", source_move=source, expected=expected)
    # Mirror startup is equal. Mixed-character trades need independently
    # scheduled offsets and cannot reuse the simultaneous button press.
    for label in ("s-lp", "c-lk"):
        target, expected, lead, trigger, _ = attacks[label]
        masks = lead + [trigger] + [0] * 130
        add(label, "trade", "Normals", target, masks, gap=CLOSE, dummy=masks, only=slug,
            expected=expected, intent="trade")


def _followups(add, slug, lookup, links):
    if slug == "peacock":
        fire = IDLE + [D, D | F, F | HP] + [0, 0, HP] * 17 + [0] * 145
        add("bang-triple", "projectile", "BangBullet_Fire2", "BangBullet_Fire3", fire,
            source_move=lookup["BangBullet_Fire2"])
        # A one-frame finger release separates the two MP edges in the taunt.
        taunt = _stream(links[lookup["Stand"]][lookup["s.Taunt"]])
        item = IDLE + taunt + [0] * 125 + [D, D | B, B | MP] + [MP] * 238 + [0] * 255
        add("taunt-heavy-drop", "projectile", "Stand", "s.ItemDrop_M", item,
            source_move=lookup["s.Taunt"], gap=490)
        grab = IDLE + [LP | LK] + [0] * 7 + [D, D | B, B | PP, 0, 0] * 16 + [0] * 470
        add("goodfellas", "super", "s.Throw_SuperChoice", "s.Beatdown", grab,
            source_move=lookup["s.ThrowSuccess"], gap=118)
    if slug == "parasoul":
        for index, suffix in enumerate(("L", "M", "H")):
            kick = LK << index
            firings = IDLE + [D, D | B, B | kick] + [0, 0, kick] * 30 + [0] * 182
            add("rapid-" + suffix.lower(), "projectile", "s.TearToss_RapidFire_ForReal",
                "s.TearToss_RapidFire2_" + suffix, firings, gap=400,
                source_move=lookup["s.TearToss_RapidFire_ForReal"])
    if slug == "umbrella":
        # Start the negative-edge motion after s.HK's airborne recovery.
        masks = IDLE + [HK] * 145 + [D | HK, D | B | HK, B] + [0] * 155
        add("wishmaker-late", "release", "Stand", "s.WishMaker", masks)
        masks = IDLE + [D, D | B, B | MK] + [0] * 45 + [U | F] + [U] * 45 + [0] * 120
        target = lookup["s.BubbleJump_Start"]
        source = next(i for i in links if target in links[i])
        add("bubble-jump", "special", source, target, masks, gap=780,
            source_move=lookup["s.BobblinBubble"])


def _additional_contacts(add, slug, moves, lookup, links):
    # Keep the original airborne dummy attempts. A grounded defender allows
    # a late jumping kick to hit on descent or behind the point after crossing.
    descents = {
        "parasoul": ("j.B+WK", "j.D+MK", "j.MK"),
        "peacock": ("j.WK", "j.MK_F", "j.MK_N", "j.MK_B"),
        "valentine": ("j.WK",),
        "beowulf": ("j.D+HK",),
        "blackdahlia": ("j.HK",),
    }
    for move in descents.get(slug, ()):
        crossing = move == "j.B+WK"
        trap = slug == "peacock" and move.startswith("j.MK")
        direction = (U | F) if crossing else U
        wait = 4 if trap else 20 if slug == "valentine" else 14
        gap = 180 if crossing or trap else 285 if slug == "blackdahlia" else 80
        lead = IDLE + [direction] * 4 + [0] * wait
        trigger = _press(links[lookup["Normals"]][lookup[move]]["steps"][0])
        masks = lead + [trigger] + [0] * (220 if trap else 95)
        for intent in ("hit", "block"):
            guard = (B if crossing else D | F if trap else F) if intent == "block" else 0
            start = 0 if trap else len(lead)
            dummy = [0] * start + [guard] * (len(masks) - start)
            add(f"{_label(move)}-descent-{intent}", "contact", "Normals", move,
                masks, gap=gap, dummy=dummy, intent=intent)

    # With variable record duration the first hit can precede the static
    # startup estimate. Also guard on the attack input, before the wind-up.
    early = {
        "umbrella": ("c.WP", "c.MP", "s.F+HP", "s.F+WP", "s.HP", "s.MP"),
        "painwheel": ("c.HK", "c.HP", "c.WP", "s.HP", "s.WP", "s.MK", "s.MP"),
        "eliza": ("s.WP",),
        "annie": ("c.HP", "s.F+HP", "s.HK", "s.HP"),
        "blackdahlia": ("s.MP",),
    }
    for move in early.get(slug, ()):
        target = lookup[move]
        trigger = _press(links[lookup["Normals"]][target]["steps"][0])
        _, _, height = _first_contact(moves[_visible(moves, target)])
        guard = (D | F) if height == 2 else F
        masks = IDLE + [trigger] + [D if move.startswith("c.") else 0] * 148
        add(f"{_label(move)}-early", "contact", "Normals", target, masks,
            gap=CLOSE, dummy=IDLE + [guard] * 149, intent="block")
    if slug == "peacock":
        # A stationary dummy gets hit by the bullet even at maximum spacing.
        add("s-hp-evade", "contact", "Normals", "s.HP", IDLE + [HP] + [0] * 140,
            gap=FAR, dummy=[0] * 30 + [U] * 4 + [0] * 111, intent="miss")
    if slug == "painwheel":
        add("back-grab-reverse", "contact", "Normals", "s.Throw_Back", IDLE + [B | LP | LK] + [0] * 164,
            gap=CLOSE, expected="s.ThrowSuccess_Back", intent="throw")
    if slug == "eliza":
        add("back-grab-full", "contact", "Normals", "s.Throw_Back", IDLE + [B | LP | LK] + [0] * 270,
            gap=CLOSE, expected="s.ThrowSuccess", intent="throw")
    if slug == "cerebella":
        # j.D+MP's opening two-tick selector can skip directly to ForReal.
        for intent, gap in (("hit", CLOSE), ("block", CLOSE), ("miss", FAR)):
            lead = IDLE + JUMP
            guard = [F if intent == "block" else 0] * 121
            add(f"j-d-mp-ready-{intent}", "contact", "Normals", "j.D+MP", lead + [D | MP] + [0] * 120,
                gap=gap, dummy=lead + guard, expected="j.D+MP_ForReal", intent=intent)


def _context(add, moves, lookup, links):
    """Emit setup-dependent probes separately. Never run these from neutral."""
    for dispatcher, category in (("IntroPose_Choice", "intro"), ("Offscreen_Idle_Loop", "team")):
        if dispatcher not in lookup:
            continue
        source = lookup[dispatcher]
        for target, condition in links[source].items():
            name = moves[target]["name"]
            if category == "intro":
                if not name.startswith("Intro_"):
                    continue
                masks = [_press(condition["steps"][0])] * 18 + [0] * 220
                requires = "pre-round intro choice"
            else:
                masks = IDLE + _stream(condition) + [0] * 180
                requires = "reserve with matching point state and team slot"
            add(_label(name), category, source, target, masks, requires=requires)
    for slot, chord in ((1, MP | MK), (2, HP | HK)):
        target = "TagOut" + str(slot)
        if target in lookup and lookup[target] in links[lookup["Stand"]]:
            add(f"tag-{slot}", "team", "Stand", target, IDLE + [chord] + [0] * 180,
                requires=f"available reserve {slot}")
