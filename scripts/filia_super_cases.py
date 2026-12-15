"""Input probes for Filia's super cancels, recovery and contact ranges."""


def super_scenarios(table):
    from filia_inventory import (B, CLOSE, D, F, HK, HP, IDLE, JUMP, KK, LK, LP, PP,
                                 _both, _first_contact, _reads_input)

    moves = table["moves"]
    commands = {
        171: ("gregor", [D, D | B, B | KK]),
        176: ("air-gregor", [D, D | B, B | KK]),
        182: ("fenrir", [F, D, D | F | PP]),
        191: ("tricobezoar", [D, D | B, B | PP]),
    }

    def add(category, label, source, target, lead, *, gap=CLOSE, jump=False, command=None):
        if not any(link["target"] == target and _reads_input(link["condition"])
                   for link in moves[source]["transitions"]):
            raise ValueError(f"Missing Filia super command {source} -> {target}")
        name, motion = commands[target]
        p1 = lead + (command or motion) + [0] * (370 if target == 182 else 315)
        p2 = IDLE + JUMP if jump else []
        p2 += [0] * (len(p1) - len(p2))
        yield from _both(f"{label}-to-{name}", category, source, target, p1, gap, p2)

    # At 300 units the third rising strike can place both centers at the
    # same integer X. The start of the rise reaches one unit farther when
    # facing left. Check both edges of each contact boundary.
    for target, gaps in ((182, (300, 356, 357, 358)), (191, (303, 304))):
        for gap in gaps:
            yield from add("super-spacing", f"gap-{gap}", 20, target, IDLE, gap=gap)

    # End the command three frames after the first active record. This is
    # inside hitstop and outside a zero-frame input buffer on recovery.
    for source, label, trigger in (
        (97, "s-lp", LP), (104, "c-lp", D | LP),
        (102, "s-hp", HP), (110, "c-hk", D | HK),
        (111, "j-lp", LP), (112, "j-lk", LK), (115, "j-hp", HP), (116, "j-hk", HK),
    ):
        air = source >= 111
        startup = _first_contact(moves[source])[0]
        lead = IDLE + (JUMP if air else []) + [trigger] + [0] * startup
        for target in ((176,) if air else (171, 182, 191)):
            yield from add("super-cancel", label, source, target, lead, jump=air)

    # Exercise the startup, active loop, and recovery transitions separately.
    # A late Updo cancel reaches aerial Gregor with the same kick input.
    hairball = [D, D | B, B | LK]
    updo = [F, D, D | F | LP]
    for source, label, start, delay, target in (
        (146, "ringlet", [D, D | F, F | LP], 5, 171),
        (146, "ringlet-spawn", [D, D | F, F | LP], 19, 171),
        (146, "ringlet-impact", [D, D | F, F | LP], 31, 171),
        (147, "psych", [D, D | F, F | LK], 5, 171),
        (148, "hairball-start", hairball, 1, 171),
        (154, "hairball-loop", hairball, 19, 171),
        (156, "hairball-end", hairball, 31, 171),
        (151, "airball-start", hairball, 1, 176),
        (155, "airball-cross", hairball, 11, 176),
        (155, "airball-late", hairball, 31, 176),
        (161, "updo-start", updo, 1, 171),
        (161, "updo-impact", updo, 11, 171),
        (164, "updo-rise", updo, 19, 176),
        (165, "updo-peak", updo, 31, 176),
    ):
        air = source in (151, 155)
        lead = IDLE + (JUMP if air else []) + start + [0] * delay
        yield from add("super-cancel", label, source, target, lead, jump=air)

    # Ground Gregor crosses sides. Try a released chord on the first free
    # tick, a motion started on that tick, and inputs during and after turn.
    gregor = IDLE + commands[171][1]
    for tick in (208, 211, 218, 225):
        lead = gregor + [0] * (tick - len(gregor))
        yield from add("super-followup", f"gregor-{tick}", 20, 182, lead, command=[B, D, D | B | PP])
