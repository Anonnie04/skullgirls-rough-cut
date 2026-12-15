"""Audit movement and attack effects that write only owner animation flags."""

from original_floor import bits


# Keep the pin set explicit. Fortune's forward air dash also writes bit 14.
# Valentine's 19 has nonempty sprite boxes. Neither qualifies here.
EFFECTS = {
    "msfortune": (1, 2, 3, 5, 7, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20,
                  21, 22, 28, 29, 30, 31, 35, 36, 37),
    "double": (40, 43, 44, 45, 46, 48),
    "painwheel": (12, 13, 14, 15, 16, 18, 19, 22, 23, 24, 25),
    "valentine": (17,),
    "robofortune": (64, 65, 66),
}
CHARACTERS = frozenset(EFFECTS)
FLAGS = frozenset({bits(18)})
PAIRED_FLAGS = FLAGS | {bits(19)}


def affects(character, reason):
    return bool(reason) and any(f"{character} child {i} in move " in reason
                                for i in EFFECTS.get(character, ()))


def _expressions(data):
    if isinstance(data, dict):
        for key, value in data.items():
            if key != "children":
                yield from _expressions(value)
    elif isinstance(data, list):
        if len(data) == 5 and type(data[1]) is bool:
            yield data
        else:
            for item in data:
                yield from _expressions(item)


def _reads_flag(data, audited):
    for expr in _expressions(data):
        # The third operand is a source for comparisons only.
        if any(flags & 0x20 and value in audited for flags, value in
               (expr[2:] if expr[1] else expr[2:4])):
            return True
    return False


def _parts(moves):
    for move in moves:
        frames = move["frames"]
        if move["tick"]:
            frames = [*frames, move["tick"]["frame"]]
        for frame in frames:
            yield frame
            yield from frame["variants"]


def _local(child, boxes, audited=FLAGS):
    for part in _parts(child["moves"]):
        if part["hit"] or part["spawns"]:
            return False
        if "sprites" in part:
            pose = part["sprites"][1]
            if pose and any(boxes[pose - 1]):
                return False
    for op, compare, left, other, dest in _expressions(child):
        # Only constants and ordinary slot/flag reads. A random draw
        # could change a later command even without an external write.
        for flags, _ in ((left, other, dest) if compare else (left, other)):
            if flags not in (0, 1, 9, 32, 40, 145):
                return False
        if compare:
            if op not in (16, 17, 18, 19, 20, 21):
                return False
            continue
        if op not in (1, 2, 3, 4, 11, 14, 15):
            return False
        if dest[0] not in (1, 32) and not (dest[0] == 40 and dest[1] in audited):
            return False
    return True


def _verified(table, name):
    fighter = table.fighter
    # Double and Painwheel use a second flag for paired effects. Ms. Fortune and
    # Valentine read that flag in gameplay and cannot use this exception.
    audited = PAIRED_FLAGS if name in ("double", "painwheel") else FLAGS
    moves = fighter["moves"][:table.supported.stop]
    if _reads_flag(fighter["entity_scripts"], audited) or _reads_flag(moves, audited):
        return set()
    if name == "msfortune" and _reads_flag(fighter["children"][0], audited):
        return set()
    # A spawn can supply its own script in addition to the child's
    # definition. Permit only literal initialization of local slots.
    candidates = set(EFFECTS[name])
    for part in _parts(moves):
        for spawn in part["spawns"]:
            if spawn["child"] in candidates and any(
                op != 1 or compare or left[0] or other[0] or dest[0] != 1
                for op, compare, left, other, dest in spawn["script"]
            ):
                candidates.discard(spawn["child"])
    return {i for i in candidates if _local(fighter["children"][i], table.boxes, audited)}


def configure(oracle):
    load = oracle.table
    checked = set()

    def table(name):
        result = load(name)
        if name in EFFECTS and name not in checked:
            result.visual.update(_verified(result, name))
            checked.add(name)
        return result

    oracle.table = table
