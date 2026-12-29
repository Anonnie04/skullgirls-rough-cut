"""Execute the point combo-reset flag on the first recovery record."""

from functools import partial


CHARACTERS = frozenset(("painwheel", "blackdahlia"))
RECOVERY = {"painwheel": {21, 106}, "blackdahlia": {21, 104}, "filia": {20, 85}}


def affects(case, frames=None, reason=None):
    if case["character"] not in CHARACTERS:
        return False
    if not frames:
        return True
    for field, other in (("", "p2_"), ("p2_", "")):
        if frames[-1][field + "hits"] < 2:
            continue
        recipient = case["opponent"] if (case["player"] == 1) == (field == "") else case["character"]
        if any(0 < row[field + "hits"] < frames[-1][field + "hits"] and
               row[other + "move"] in RECOVERY.get(recipient, ()) for row in frames):
            return True
    return False


def configure(oracle):
    from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_ESP, UC_X86_REG_ESI, UC_X86_REG_EDX
    scene = oracle.collision
    if getattr(scene, '_combo_recovery', False):
        return
    create = scene.participants

    def apply(point, original, frame, **kwargs):
        native = point.native
        if (frame["serialized_flags"] & 0x200000 and
                (getattr(scene, '_resource_combo_recovery', False) or
                 point.current in RECOVERY.get(point.tables.arguments[2], ())) and
                any(native.cpu.mem_read(point.actor + 0x36C, 4))):
            # 0044E3B7..0044E405 maps bit 5 of the third serialized
            # byte to bit 4 of +1B. The normal descriptor probe starts
            # after this branch. Recreate its original frame and stack.
            native.put(point.args + 0x1B, "B", (frame["serialized_flags"] >> 17) & 0x10)
            cpu = native.cpu
            cpu.reg_write(UC_X86_REG_ESI, point.actor)
            cpu.reg_write(UC_X86_REG_EDX, point.args)
            cpu.reg_write(UC_X86_REG_EBP, native.stack)
            cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x500)
            native.run(0x49AB40, 0x49AB5D)
        return original(frame, **kwargs)

    def participants(*args):
        pair = create(*args)
        if getattr(scene, '_resource_combo_recovery', False) or any(p.tables.arguments[2] in CHARACTERS for p in pair):
            for p in pair:
                p.apply_frame = partial(apply, p, p.apply_frame)
        return pair

    scene.participants = participants
    scene._combo_recovery = True
