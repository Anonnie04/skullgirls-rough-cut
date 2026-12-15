"""Publish camera bounds and advance hitstop during Umbrella captures."""

from functools import partial


CHARACTERS = frozenset({"umbrella"})


def affects(case, frames, reason):
    """Resample attempted throws and any stream with evidence of a capture."""
    if case["character"] not in CHARACTERS:
        return False
    if case.get("category") == "throw" or case.get("intent") in ("throw", "tech"):
        return True
    if any(row["holding"] or row["p2_holding"] for row in frames):
        return True
    # A stop inside the capture rescan may precede the first holding
    # sample. Check the prior startup on either physical side as well.
    starters = (182, 183, 184, 185, 186, 196, 197)
    return bool(reason) and ("capture" in reason or "throw" in reason
                             or any(row["move"] in starters or row["p2_move"] in starters
                                    for row in frames))


def _select(point, ordinary):
    if point.holding:
        from unicorn.x86_const import UC_X86_REG_EDI
        # FUN_004981D0 normally runs before the command scan. Publish just
        # the viewport block skipped by the isolated selector. Read the
        # live camera again on later ticks, including ThrowChomp.
        point.native.cpu.reg_write(UC_X86_REG_EDI, point.actor)
        point.native.run(0x498423, 0x498456)
    return ordinary()


def _second_owner(scene, point, advance, keys):
    # The reversed capture path runs P2 before the attached P1 and
    # bypasses the ordinary frozen-second branch. Use exactly P1's
    # native frozen scan, except on the same-tick capture rescan.
    if keys is not None and point.holding and point.slot(0x34) > 0:
        scene.freeze(point, keys)
        return point.snapshot()
    return advance(keys)


def configure(oracle):
    create = oracle.collision.participants

    def participants(*args):
        pair = create(*args)
        for point in pair:
            if point.tables.arguments[2] in CHARACTERS:
                point.select = partial(_select, point, point.select)
                if point is pair[1]:
                    point.advance = partial(_second_owner, oracle.collision, point, point.advance)
        return pair

    oracle.collision.participants = participants
