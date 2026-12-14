"""Check original owner flag writes and the input following a return tag."""

from itertools import product

from original_floor import AirRecords, bits


def compare_bubble_return(native, path, load, failures):
    from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_ESI
    fighter = load("umbrella")
    child = fighter["children"][66]
    commands = {128: 205, 256: 206, 512: 208}
    attempts = {(t, 256) for t in (246, 260, 278, 320, 321, 322, 329)}
    attempts.update(product((246, 320), (128, 512)))
    remaining = set(product(range(2), range(2), (520, 940), range(2), attempts))
    cases = tags = blocked = rearmed = 0

    def assignment(move, record):
        script = child["moves"][move]["frames"][record]["script"]
        write, = [op for op in script if op[4] == [0xB0, bits(16)]]
        return [write]

    setup, release = assignment(1, 1), assignment(7, 0)
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        marker, *args = line.split()
        if marker != "U":
            raise ValueError("Bad bubble return trial")
        side, right, gap, tag, tick, key, move, before, source, selected, after, live = map(int, args)
        remaining.remove((side, right, gap, tag, (tick, key)))
        if move not in (3, 5, 7) or fighter["moves"][source]["name"] != "Crouching":
            raise ValueError(f"Unexpected bubble or command state {line}")

        probe = AirRecords(native, fighter, right, 0, 0, 0, 0, 0)
        owner, bubble = probe.actor, probe.actor + 0x2000
        probe.set(5, 1)
        probe.set(0x3E, 2)
        native.cpu.reg_write(UC_X86_REG_ESI, bubble)
        native.cpu.reg_write(UC_X86_REG_EDI, owner)
        native.run(0x49A412, 0x49A430)

        def write(script):
            probe.actor = bubble
            probe.dispatch(script)
            probe.actor = owner

        def flag():
            probe.dispatch([[1, False, [32, bits(16)], [0, 0], [1, 0x63]]])
            return int(probe.slot(0x63))

        write(setup)
        if flag() != 1:
            raise ValueError("Original setup did not set the bubble flag")
        if move == 7:
            write(release)
        expected = flag()
        history = bytearray(probe.neutral * 3)
        history[0], history[28], history[56] = (2, 3, 4) if right else (2, 1, 0)
        history[59 + key.bit_length() - 5] = history[59 + 6] = 0
        native.cpu.mem_write(probe.inputs + 61 * 28, bytes(history))
        links = fighter["moves"][source]["transitions"]
        permitted = any(probe.matches(link["condition"]) for link in links if link["target"] == commands[key])
        # The source command is checked before the bubble's end record runs.
        if tick == 321:
            write(release)
        cases += 1
        tags += tag
        blocked += not permitted
        rearmed += permitted and key == 256
        if (before != expected or after != flag() or permitted != (selected == commands[key]) or live > 1):
            failures.append(dict(bubble_return=line, expected=expected, permitted=permitted, after=flag()))
    if remaining:
        raise ValueError(f"Missing {len(remaining)} bubble return trials")
    return dict(cases=cases, tags=tags, blocked=blocked, rearmed=rearmed)


# direction, buttons, flag, child. Use the standing command conditions
# and the real child's cleanup record, including conditional assignments.
RETURN_MOVES = {
    "blackdahlia": [(2, 48, 24, 31), (2, 384, 25, 30), (1, 48, 28, 34)],
    "double": [(2, 384, 14, 80)],
    "fukua": [(2, button, 29, 2) for button in (16, 32, 64)],
    "marie": [(1, 128, 14, 35), (2, 512, 14, 35), (2, 16, 15, 33), (2, 64, 15, 33)],
    "parasoul": [(0, 256, 24, 44), (0, 512, 24, 45)],
    "peacock": [(2, 384, 22, 52)],
    "robofortune": [(1, 48, 29, 57)],
    "squigly": [(1, 384, 20, 66)],
    "umbrella": [(1, 128, 14, 65), (1, 256, 16, 66), (1, 512, 23, 68), (2, 384, 28, 57)],
}


def release_assignment(child, flag):
    for move in child["moves"]:
        records = list(move["frames"])
        if move.get("tick"):
            records.append(move["tick"]["frame"])
        scripts = [move["script"]] + [part["script"] for frame in records
                                      for part in [frame, *frame["variants"]]]
        for script in scripts:
            for op, test, left, right, dest in script:
                if (not test and op in (1, 14) and left == [0, 0] and dest[0] in (40, 176)
                        and dest[1] == bits(flag)):
                    return [op, test, left, right, dest]
    raise ValueError(f"No original release for {flag}")


def compare_returns(native, path, load, failures):
    from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_ESI

    remaining = {(name, *move, side, right, gap) for name, moves in RETURN_MOVES.items()
                 for move, side, right, gap in product(moves, range(2), range(2), (1060, 1460))}
    held = released = controls = active = 0
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        marker, name, *values = line.split()
        if marker != "T":
            raise ValueError(f"Bad command return row {line}")
        (direction, key, flag, child, side, right, gap, armed, tag, back, saved, after, live,
         cleared, gone) = map(int, values)
        remaining.remove((name, direction, key, flag, child, side, right, gap))
        fighter = load(name)
        stand = next(move for move in fighter["moves"] if move["name"] == "Stand")
        if not any([32, bits(flag)] in (test[2], test[4]) for link in stand["transitions"]
                   for step in link["condition"]["steps"] for test in step["tests"]):
            raise ValueError(f"Missing command restriction for {name} bit {flag}")
        assignment = release_assignment(fighter["children"][child], flag)
        probe = AirRecords(native, fighter, right, 0, 0, 0, 0, 0)
        owner, effect = probe.actor, probe.actor + 0x2000
        # Keep the original owner alive as in the entity table. This probes
        # the handoff and eventual release separately from the child's clock.
        probe.dispatch([[1, False, [0, bits(saved)], [0, 0], [32, bits(flag)]]])
        native.cpu.reg_write(UC_X86_REG_ESI, effect)
        native.cpu.reg_write(UC_X86_REG_EDI, owner)
        native.run(0x49A412, 0x49A430)
        probe.actor = effect
        probe.dispatch([[1, False, [40, bits(flag)], [0, 0], [1, 0x63]]])
        retained = int(probe.slot(0x63))
        if assignment[0] == 14:
            if assignment[3] != [32, bits(flag)]:
                raise ValueError("Unexpected release predicate")
            # Exercise Fukua's conditional write with the responsible shot.
            probe.dispatch([[1, False, [0, bits(1)], [0, 0], [32, bits(flag)]]])
        probe.dispatch([assignment])
        probe.actor = owner
        probe.dispatch([[1, False, [32, bits(flag)], [0, 0], [1, 0x63]]])
        if (retained != after or retained != saved or probe.slot(0x63) != 0 or
                not 0 <= armed < tag < back or (after and not live) or
                (gone >= 0 and not back <= cleared <= gone) or (not after and cleared != back)):
            failures.append(dict(return_command=line, retained=retained, release=probe.slot(0x63)))
        held += after
        controls += not after
        released += bool(after and cleared >= 0)
        active += cleared < 0
    if remaining:
        raise ValueError(f"Missing {len(remaining)} command return trials")
    return dict(fighters=len(RETURN_MOVES), held=held, expired_controls=controls,
                observed_releases=released, still_held=active)


def compare_identifiers(native, path, load, failures):
    """Execute the tag writes and word comparisons isolated from other move predicates."""
    import copy

    dahlia = load("blackdahlia")
    barrel = dahlia["children"][30]["moves"][1]["transitions"][0]["condition"]
    launch = dahlia["moves"][228]["frames"][18]["script"]
    hunger = load("umbrella")["children"]
    popup = hunger[0]["moves"][0]["tick"]["frame"]["variants"][20]["spawns"][0]["script"]
    branch = hunger[8]["moves"][0]["transitions"][3]["condition"]
    marie = load("marie")
    throw = marie["moves"][149]["frames"][0]["spawns"][0]["script"]
    vacuum = marie["children"][37]["moves"][10]["tick"]["frame"]["variants"][1]["condition"]

    def identifier(script, condition, slot, parent=False):
        write, = [op for op in script if op[2][0] == 0x24 and op[4] == [1, slot]]
        link = copy.deepcopy(condition)
        tests = link["steps"][0]["tests"]
        test, = [op for op in tests if op[0] == 0x16 and op[4] == write[2]]
        link["steps"][0]["tests"] = [test]
        actor = AirRecords(native, dahlia, True, 0, 0, 0, 0, 0)
        owner = actor.actor
        actor.dispatch([write])
        word = native.get(owner - native.entity + slot * 4, "I")[0]
        if parent:
            actor.actor += 0x2000
            native.put(actor.actor + 0x2E4, "I", owner)
        for payload in (word, word ^ 1, 0, 0x80000000):
            native.put(owner + slot * 4, "I", payload)
            for opcode in (0x16, 0x17):
                test[0] = opcode
                if actor.matches(link) != ((payload == write[2][1]) == (opcode == 0x16)):
                    failures.append(dict(identifier=hex(word), opcode=opcode, payload=hex(payload)))
        if word != write[2][1]:
            failures.append(dict(identifier=hex(word), expected=hex(write[2][1])))
        return word

    expected = identifier(launch, barrel, 0xAD, True)
    identifier(popup, branch, 0xA8)
    identifier(throw, vacuum, 0xAA)
    remaining = set(product(range(2), range(2), (384, 640, 768, 896)))
    cases = 0
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        marker, *fields = line.split()
        if marker != "B":
            raise ValueError(f"Bad barrel trial {line}")
        side, right, keys, entry, emitted, signal, rolling, last, word = map(int, fields[:9])
        start, speed, first, end = map(float, fields[9:])
        remaining.remove((side, right, keys))
        sign = 1 if right else -1
        if (word != expected or entry != 228 or not 0 <= emitted < signal or rolling != signal + 2
                or first != start + sign * speed or sign * (end - first) <= 0 or last == 1):
            failures.append(dict(barrel=line, expected=hex(expected)))
        cases += 1
    if remaining:
        raise ValueError(f"Missing barrel cases {remaining}")
    return dict(launches=cases, identifiers=3, word_tests=24)
