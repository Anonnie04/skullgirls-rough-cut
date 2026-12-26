"""Scoped native temporary incoming-script pass for legal Painwheel s.HP armor hits.

Only the caller's paired fixture installs this helper. The ordinary roster
reference and its historical banks retain their conservative flag-2 stop.
"""
import struct

from filia_reference import UnsupportedTransition


def temporary_incoming(point):
    """Run 0049ADD5..0049AFD1, including the original save/restore loop."""
    from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_EDI, UC_X86_REG_ESI, UC_X86_REG_ESP
    script = point.incoming
    if script is None or len(script) * 36 > 0x1000:
        raise UnsupportedTransition("Painwheel armor lacks a bounded pending incoming script")
    n = point.native
    for index, (op, test, left, other, dest) in enumerate(script):
        following = point.code + 36 * (index + 1) if index + 1 < len(script) else 0
        n.put(point.code + 36 * index, "9I", *left, *other, *dest, int(test), following, op)
    incoming, = struct.unpack("<I", n.cpu.mem_read(point.actor + 0x380, 4))
    # The command matcher repacks args for its next call. This temporary
    # record supplies only the expression-mode byte consumed by this block.
    n.put(point.args + 0x1c, "B", 2)
    n.put(point.actor + 0x380, "I", point.code if script else 0)
    n.put(n.stack - 0x2dc, "I", point.args)
    n.put(n.stack - 0x30c, "I", point.actor)
    cpu = n.cpu
    cpu.reg_write(UC_X86_REG_EBP, n.stack)
    cpu.reg_write(UC_X86_REG_EDI, point.args)
    cpu.reg_write(UC_X86_REG_ESI, point.actor)
    cpu.reg_write(UC_X86_REG_ESP, n.stack - 0x800)
    before = bytes(cpu.mem_read(point.actor, 0xb1 * 4))
    try:
        n.run(0x49add5, 0x49afd1)
    finally:
        n.put(point.actor + 0x380, "I", incoming)
    after = bytes(cpu.mem_read(point.actor, 0xb1 * 4))
    keep = {0x5d, 0x54, 0x56, 0x5b}
    if any(before[4*i:4*i+4] != after[4*i:4*i+4] for i in range(0xb1) if i not in keep):
        raise RuntimeError("Original temporary incoming pass changed a restored float slot")
    point._armor_temp_read = True


def configure(oracle):
    scene = oracle.collision
    participants = scene.participants
    holder = []

    def create(*args):
        pair = participants(*args)
        holder[:] = pair
        for point in pair:
            if point.tables.arguments[2] != "painwheel":
                continue
            ordinary_frame = point.apply_frame
            ordinary_animate = point.animate

            def frame(data, *, variant=False, point=point, ordinary=ordinary_frame):
                if data["flags"] != 2:
                    return ordinary(data, variant=variant)
                tick = point.move.get("tick")
                if (point.current != 117 or point.move["name"] != "s.HP_Normal" or not variant or not tick
                        or data not in tick["frame"]["variants"] or data["destroy"]
                        or data["hit"] or data["clear_hit"] or data["spawns"]
                        or not point.slot(6) or point.slot(0x7b) <= 0):
                    raise UnsupportedTransition(f"unreviewed temporary Painwheel armor record: move={point.current}, variant={variant}, hit={point.slot(6)}, armor={point.slot(0x7b)}, member={bool(tick and data in tick['frame']['variants'])}")
                temporary_incoming(point)
                return ordinary(dict(data, flags=0), variant=True)

            def animate(point=point, ordinary=ordinary_animate):
                if point.incoming is not None and point.current == 117 and point.slot(0x7b) > 0:
                    # An absorbed hit re-evaluates the current authored record;
                    # it does not spend a second animation tick. The ordinary
                    # paired adapter advances here for newly selected s.Hit.
                    record, = struct.unpack("<i", point.native.cpu.mem_read(point.actor + 0x3a4, 4))
                    point.apply_record(record)
                    point.set(6, 0)
                    point.set(7, 0)
                    result = record
                else:
                    result = ordinary()
                if getattr(point, "_armor_temp_read", False) and point.incoming is not None:
                    if point.current != 117 or point.slot(0x7b) < 0:
                        raise UnsupportedTransition("Painwheel armor break needs a separate incoming continuation")
                    # Flag 2 reads the pending descriptor without consuming its
                    # native pointer. The paired fixture's Python latch describes
                    # an unexecuted ordinary hit; that path was not selected.
                    point.incoming = None
                point._armor_temp_read = False
                return result

            point.apply_frame = frame
            point.animate = animate
        return pair

    scene.participants = create
    return holder
