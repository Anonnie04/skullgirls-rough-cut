"""Original stage publication of reserve availability for live team fixtures.

This is the roster scan in 0058A190, after actor updates and before team
request dispatch. It reads the actual reserve actors; it does not select a
requested command or consume any host observation.
"""

from filia_reference import UnsupportedTransition
from original_camera import OriginalCamera


def availability(native, point, reserves, player):
    """Publish slot 1C from the original reserve-health/slot-96 scan.

    The intervening point-category calculation produces slot 22 and is
    outside this helper. Preserve that separately initialized field while
    running the original availability publisher with its unchanged value.
    The native blocks also publish the point origin to each reserve.
    """
    from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_EDI,
                                   UC_X86_REG_ESI, UC_X86_REG_ESP,
                                   UC_X86_REG_ECX, UC_X86_REG_XMM2,
                                   UC_X86_REG_XMM3)
    if player not in (1, 2) or [r.slot_number for r in reserves] != [1, 2]:
        raise ValueError("Expected two ordered reserves on one team")
    cpu = native.cpu
    raw = getattr(cpu, "cpu", cpu)
    saved = raw.context_save()
    stage = 0x20a2000
    offset = (player - 1) * 3
    members = [0] * 6
    members[offset] = point.actor
    for reserve in reserves:
        members[offset + reserve.slot_number] = reserve.actor
    try:
        native.put(stage + 0x19c, "6I", *range(6))
        native.put(stage + 0x1d4, "6I", *members)
        native.put(native.stack - 0x124, "I", offset)
        native.put(native.stack - 0x120, "I", point.actor)
        native.put(native.stack - 0x158, "i", int(point.x))
        native.put(native.stack - 0x144, "i", int(point.y + native.floor))
        native.put(native.stack - 0x130, "I", 0)
        native.put(native.stack - 0x160, "H", 0x101)
        native.put(native.stack - 0x140, "H", 0)
        native.put(native.stack - 0x13c, "H", 0)
        native.put(0xc6e108, "I", OriginalCamera.hash("SnapoutLockTimeOK"))
        cpu.reg_write(UC_X86_REG_EBP, native.stack)
        cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x800)
        cpu.reg_write(UC_X86_REG_EDI, stage)
        cpu.reg_write(UC_X86_REG_ESI, offset)
        cpu.reg_write(UC_X86_REG_XMM2, int.from_bytes(
            bytes(cpu.mem_read(point.actor + 0xe0, 4)), "little"))
        cpu.reg_write(UC_X86_REG_XMM3, 0)
        # 58CE82 initializes the reserve iterator. 58D05A begins the
        # separate point-category/slot-22 calculation.
        native.run(0x58ce82, 0x58d05a)
        cpu.reg_write(UC_X86_REG_ESI, point.actor)
        cpu.reg_write(UC_X86_REG_ECX, int(point.slot(0x22)))
        native.run(0x58d0cb, 0x58d1f9)
        values = [point.slot(0x1c), *[r.slot(0x1c) for r in reserves]]
        if any(v not in (-1, 0, 1) for v in values):
            raise UnsupportedTransition("invalid original team availability")
        return dict(point=values[0], reserves=values[1:],
                    health=[r.slot(0x40) for r in reserves],
                    available=[r.slot(0x96) for r in reserves])
    finally:
        raw.context_restore(saved)
