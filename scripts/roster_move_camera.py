"""Expose native viewport bounds to selected grounded captures and flight records."""

from functools import partial


# Ground throw attempt, success and escape entries. Capture() binds the
# actual attempt before the original rescans its authored successor.
_GROUND = {"beowulf": (169, 170, 171), "blackdahlia": (138, 139, 144)}
# Aerial Timpani starts at 210 and reads the ceiling in its loop and end.
_RECORDS = {"painwheel": (200, 201, 215, 216), "bigband": (210, 211, 212)}
CHARACTERS = frozenset(_GROUND) | frozenset(_RECORDS)


def affects(case, frames=None, reason=None):
    name = case.get("character")
    if name not in CHARACTERS:
        return False
    moves = _GROUND.get(name) or _RECORDS[name]
    if not frames or any(case.get(key) in moves for key in
                         ("source", "source_move", "primary_target", "expected_move")):
        return True
    fields = ("move", "p2_move") if case["opponent"] == name else (
        ("move",) if case["player"] == 1 else ("p2_move",))
    if name in _GROUND:
        # A failed incidental startup (for example during RushGrab)
        # has no viewport consumer. Keep its existing cache entry.
        if (reason or "").endswith("capture in s.ThrowAttempt"):
            return True
        moves = moves[1:]
    return any(row[field] in moves for row in frames for field in fields)


def _bounds(point):
    from unicorn.x86_const import UC_X86_REG_EDI
    point.native.cpu.reg_write(UC_X86_REG_EDI, point.actor)
    point.native.run(0x498423, 0x498456)


def _select(owner, select):
    if owner.holding and getattr(owner, "_ground_camera", False):
        _bounds(owner)
    return select()


def _record(point, moves, apply, index):
    # The selected move can change on this very tick. Read the viewport
    # before applying the first record as well as held and immediate ones.
    if point.current in moves:
        _bounds(point)
    return apply(index)


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_move_camera", False):
        return
    create, capture = scene.participants, scene.capture

    def participants(*args):
        pair = create(*args)
        for point in pair:
            name = point.tables.arguments[2]
            if name in _GROUND:
                point.select = partial(_select, point, point.select)
            if name in _RECORDS:
                point.apply_record = partial(_record, point, _RECORDS[name], point.apply_record)
        return pair

    def begin(owner, victim, hits, side):
        name = owner.tables.arguments[2]
        if name in _GROUND:
            owner._ground_camera = owner.current == _GROUND[name][0]
        return capture(owner, victim, hits, side)

    scene.participants = participants
    scene.capture = begin
    scene._move_camera = True
