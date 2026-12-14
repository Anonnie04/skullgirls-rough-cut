"""Run the verified executable's final life and recoverable life writes."""

import struct


def settle_life(cpu, entity, stack):
    # Load Unicorn after the caller has added its optional module directory.
    from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_EIP, UC_X86_REG_ESI,
                                   UC_X86_REG_ESP, UC_X86_REG_FPCW)
    cpu.reg_write(UC_X86_REG_ESI, entity)
    cpu.reg_write(UC_X86_REG_EBP, stack)
    cpu.reg_write(UC_X86_REG_ESP, stack - 0x800)
    cpu.reg_write(UC_X86_REG_FPCW, 0x37F)
    # FUN_0049a7f0 after the incoming and reaction expressions. The
    # original calls 006f3820 for both slots, even on fractional hits.
    cpu.emu_start(0x49B5D4, 0x49B61A, count=20000)
    if cpu.reg_read(UC_X86_REG_EIP) != 0x49B61A:
        raise RuntimeError("Original life settlement did not return")
    return struct.unpack("<ff", cpu.mem_read(entity + 0x100, 8))
