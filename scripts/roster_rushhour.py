"""Supply Double's Rush Hour scripts with the original viewport edges."""

from functools import partial


CHARACTERS = frozenset({"double"})
RUSH_HOUR = 185
CAR = 186


def affects(case, frames, reason):
    if case["character"] not in CHARACTERS:
        return False
    # The first edge read is well after the visible startup. Include a
    # stopped transition that explicitly named either camera-consuming move.
    if reason and any(f"move {i}" in reason for i in (RUSH_HOUR, CAR)):
        return True
    return any(row["move"] in (RUSH_HOUR, CAR) or row["p2_move"] in (RUSH_HOUR, CAR)
               for row in frames)


def _record(point, ordinary, index):
    # The exit marker reads slots 15 and 16. The car's tick variants
    # also read the edges as the viewport changes during the drive.
    if (point.current == RUSH_HOUR and index == 18) or point.current == CAR:
        from unicorn.x86_const import UC_X86_REG_EDI
        point.native.cpu.reg_write(UC_X86_REG_EDI, point.actor)
        point.native.run(0x498423, 0x498456)
    return ordinary(index)


def configure(oracle):
    create = oracle.collision.participants

    def participants(*args):
        pair = create(*args)
        for point in pair:
            if point.tables.arguments[2] in CHARACTERS:
                point.apply_record = partial(_record, point, point.apply_record)
        return pair

    oracle.collision.participants = participants
