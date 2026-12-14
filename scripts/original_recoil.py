"""Grounded contact recoil against the original physics and box checks."""

import struct


def recoil_table(data):
    records = [x for x in data["moves"] if x["name"] in ("s.Hit", "s.BlockStunStart")]
    return records, data["camera_bounds"], data["initial"][0x37]


def recoil_frames(cpu, entity, owner, scratch, stack, done, table, hit, right, guard, gap,
                  put, get, reaction):
    from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EDI, UC_X86_REG_EIP,
                                   UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_XMM1, UC_X86_REG_XMM2,
                                   UC_X86_REG_XMM4)
    moves, box, friction = table
    sign = 1 if right else -1
    definition, camera, stage = scratch, scratch + 0x1000, scratch + 0x2000
    low, high = (2245, 3655) if right else (95, 1505)
    x = (high + box[2] - gap if right else low - box[2] + gap) + 0.25
    cpu.mem_write(0xC5EA4C, struct.pack("<I", camera))
    cpu.mem_write(0xC5D9F8, struct.pack("<I", stage))
    cpu.mem_write(stage + 0x10, struct.pack("<i", 3750))
    cpu.mem_write(camera + 0x25C, struct.pack("<4i", 940, 64, low, high))
    cpu.mem_write(definition + 0x360, struct.pack("<4i", *box))
    cpu.mem_write(entity + 0x330, struct.pack("<I", definition))
    cpu.mem_write(entity + 0x37C, struct.pack("<I", owner))
    cpu.mem_write(entity + 0x366, bytes([64]))
    cpu.mem_write(owner + 0x328, bytes(8))
    reaction(moves, hit, guard, sign, sign, sign, [0, 0])
    cpu.mem_write(entity + 0x2F4, struct.pack("<ffii", x, 0, int(x), 0))
    for slot, value in ((0x3B, 3), (0x37, friction), (0xA3, 1)):
        put(entity, slot, value)

    def step(start, end, motion=False):
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_ESP, stack if motion else stack - 0x800)
        cpu.reg_write(UC_X86_REG_EDI, entity)
        cpu.reg_write(UC_X86_REG_ESI, entity)
        cpu.reg_write(UC_X86_REG_ECX, entity if motion else 1)
        cpu.reg_write(UC_X86_REG_XMM1, 0)
        cpu.reg_write(UC_X86_REG_XMM2, 0x3F800000)
        cpu.reg_write(UC_X86_REG_XMM4, 0)
        cpu.emu_start(start, end, count=1200)
        if cpu.reg_read(UC_X86_REG_EIP) != end:
            raise RuntimeError("Corner recoil step did not finish")

    for tick in range(int(get(0x34)) + 9):
        if tick and get(0x34):
            step(0x499A61, 0x499AB2)
        elif tick:
            # Integrate movement and drag, then test the original box
            # before committing the accumulated movement to the body.
            cpu.mem_write(entity + 0x328, bytes(8))
            step(0x49BA6C, 0x49BB7D)
            step(0x49BC5C, 0x49BFC9)
            cpu.mem_write(stack, struct.pack("<Iff", done, get(0x328 // 4), 0))
            step(0x49C840, done, motion=True)
        # The drag routine stops at positive zero regardless of facing.
        # Only change the sign of nonzero local velocity for world X.
        speed = get(0x9E)
        yield (get(0x34), get(0x328 // 4, owner), get(0x2F4 // 4), speed * get(0x38) if speed else speed,
               get(0x5F), get(0x60), low, high)
