"""Publish the native viewport during selected point-to-point air throws."""
from functools import partial


_ATTEMPTS = {"beowulf": (176, 177), "blackdahlia": (149, 150), "eliza": (162, 163)}
CHARACTERS = frozenset(_ATTEMPTS)


def affects(case, frames=None, reason=None):
    name = case.get("character")
    if name not in CHARACTERS:
        return False
    attempts = _ATTEMPTS[name]
    if not frames or any(case.get(k) in attempts for k in
                         ("source", "source_move", "primary_target", "expected_move")):
        return True
    sides = ("", "p2_") if case["opponent"] == name else ("" if case["player"] == 1 else "p2_",)
    # A successful grab changes moves before the contact tick is observed.
    return any(row.get(side + "move") in attempts or row.get(side + "holding")
               for side in sides for row in frames)


def _select(owner, select):
    if owner.holding and getattr(owner, "_air_camera", False):
        from unicorn.x86_const import UC_X86_REG_EDI
        # FUN_004981D0 samples the viewport before scanning move links,
        # including the second command scan on a successful capture.
        owner.native.cpu.reg_write(UC_X86_REG_EDI, owner.actor)
        owner.native.run(0x498423, 0x498456)
    return select()


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_air_camera", False):
        return
    create, capture = scene.participants, scene.capture

    def participants(*args):
        pair = create(*args)
        for owner in pair:
            if owner.tables.arguments[2] in CHARACTERS:
                owner.select = partial(_select, owner, owner.select)
        return pair

    def begin(owner, victim, hits, side):
        name = owner.tables.arguments[2]
        if name in CHARACTERS:
            owner._air_camera = owner.current in _ATTEMPTS[name]
        return capture(owner, victim, hits, side)

    scene.participants = participants
    scene.capture = begin
    scene._air_camera = True
