"""Original regular-tag role, meter and opponent-pointer handoff.

The actors and their authored tag requests already exist. This helper runs
the same x86 stage prefix as the Stunt Double fixture, using the actual
outgoing point as requestor. It never reconstructs a fighter's resources.
"""
import struct

from filia_reference import UnsupportedTransition


def _read(native, address, fmt):
    return struct.unpack("<" + fmt, native.cpu.mem_read(address, struct.calcsize("<" + fmt)))[0]


def regular_tag(incoming, outgoing, enemy, player, old_slot, new_slot, *, order=None, advance=True):
    """Consume a real outgoing TagOut request and preserve both actor objects.

    ``order`` contains the three absolute slots in the stage's current
    point/reserve order. Reuse the returned order on the return tag.
    The unavailable third slot may have no actor in this two-member probe.
    """
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBP, UC_X86_REG_ECX,
                                   UC_X86_REG_EDI, UC_X86_REG_ESP, UC_X86_REG_XMM5,
                                   UC_X86_REG_XMM7, UC_X86_REG_EDX)
    if player not in (1, 2) or old_slot == new_slot or old_slot not in range(3) or new_slot not in range(3):
        raise ValueError("Invalid original regular-tag team")
    n = incoming.native
    if outgoing.native.cpu is not n.cpu or enemy.native.cpu is not n.cpu:
        raise ValueError("Tag actors must share one original machine")
    request = outgoing.slot(0x93)
    if request not in (1, 2, -1, -2) or outgoing.slot(0x1b) != 1 or incoming.slot(0x1b) != 0:
        raise UnsupportedTransition("regular tag requires an authored outgoing request")
    order = list(order) if order is not None else [old_slot, *[slot for slot in range(3) if slot != old_slot]]
    if sorted(order) != [0, 1, 2] or order[0] != old_slot or order[abs(int(request))] != new_slot:
        raise UnsupportedTransition("regular tag request disagrees with stage roster order")
    base = outgoing.viewport.base
    saved_stage = bytes(n.cpu.mem_read(base + 0x17c, 0x180))
    offset = (player-1)*3
    members, ordering = [0]*6, list(range(6))
    members[offset+old_slot] = outgoing.actor
    members[offset+new_slot] = incoming.actor
    members[3-offset] = enemy.actor
    ordering[offset:offset+3] = [offset+slot for slot in order]
    before = {"outgoing": bytes(n.cpu.mem_read(outgoing.actor, 0x2c4)),
              "incoming": bytes(n.cpu.mem_read(incoming.actor, 0x2c4))}
    meter = outgoing.slot(0x42)
    try:
        n.put(base+0x17c, "II", enemy.actor, enemy.actor+0x3ec)
        n.put(base+0x19c, "6I", *ordering)
        n.put(base+0x1d4, "6I", *members)
        n.cpu.reg_write(UC_X86_REG_EDI, base)
        n.cpu.reg_write(UC_X86_REG_ECX, outgoing.actor)
        n.cpu.reg_write(UC_X86_REG_EBP, n.stack)
        n.cpu.reg_write(UC_X86_REG_ESP, n.stack-0x800)
        n.cpu.reg_write(UC_X86_REG_XMM5, 0)
        n.cpu.reg_write(UC_X86_REG_XMM7, 0x3f800000)
        n.run(0x58d4fb, 0x5a6c9d)
        handoff_mode = _read(n, n.cpu.reg_read(UC_X86_REG_EBP)+0x14, "B")
        if handoff_mode not in (0, 1):
            raise UnsupportedTransition("unknown original handoff animation mode")
        selected = _read(n, base+0x19c+offset*4, "I")
        next_order = [_read(n, base+0x19c+(offset+i)*4, "I")-offset for i in range(3)]
        if (selected != offset+new_slot or incoming.slot(0x1b) != 1 or outgoing.slot(0x1b) != 0
                or _read(n, enemy.actor+0x2d8, "I") != incoming.actor
                or outgoing.slot(0x42) != 0 or incoming.slot(0x42) != meter):
            raise UnsupportedTransition("unverified original regular-tag handoff")
        # Before the record callers, this block can only publish role,
        # opponent identity, team meter and the shared team input field.
        changed = {}
        for name, actor in (("outgoing", outgoing), ("incoming", incoming)):
            after = bytes(n.cpu.mem_read(actor.actor, 0x2c4))
            slots = [slot for slot in range(0xb1) if before[name][slot*4:slot*4+4] != after[slot*4:slot*4+4]]
            if set(slots)-{0x1b, 0x31, 0x42, 0x94}:
                raise UnsupportedTransition("regular tag prefix changed a character resource")
            changed[name] = slots
    finally:
        n.cpu.mem_write(base+0x17c, saved_stage)
        n.put(0, "I", 0)
    # Same original post-prefix publication as roster_stunts._switch.
    n.cpu.reg_write(UC_X86_REG_EAX, incoming.actor)
    n.run(0x5a6e0d, 0x5a6e17)
    # 58D59B clears the request on EAX. In the guard fixture EAX is
    # the incoming requestor; for a regular tag it is the outgoing one.
    n.cpu.reg_write(UC_X86_REG_EAX, outgoing.actor)
    n.run(0x58d59b, 0x58d5a5)
    if outgoing.slot(0x93) != 0:
        raise UnsupportedTransition("original stage did not consume the tag request")
    outgoing.point = incoming.point = incoming.actor
    if advance:
        # Follow the argument actually passed by 58D55C, as tested at
        # 5A6E50. Mode zero advances the outgoing actor; mode one clears
        # its installed descriptor instead. Both advance the incoming.
        if handoff_mode == 0:
            outgoing.advance(None)
        else:
            n.cpu.reg_write(UC_X86_REG_EAX, outgoing.actor)
            n.run(0x5a6e87, 0x5a6e98)
            outgoing.hit = None
        incoming.advance(None)
        n.cpu.reg_write(UC_X86_REG_EDX, incoming.actor)
        n.run(0x58d43c, 0x58d443)
    return dict(order=next_order, old_slot=old_slot, new_slot=new_slot,
                request=int(request), prefix_changes=changed, meter=meter,
                outgoing_move=outgoing.current, incoming_move=incoming.current,
                animation_mode=handoff_mode)
