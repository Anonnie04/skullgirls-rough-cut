"""Run the original zero-selector release branch for attached point victims.

00499980 at 0049BB7D..0049BBF3 releases a capture when slot 6F is zero,
without selecting or applying a victim pose. Immediate cancel chains can
clear that slot on entry before the ordinary attachment pass.
"""
import struct
from filia_reference import _Throw


def configure(oracle):
    if getattr(_Throw, '_zero_selector_release', False):
        return
    ordinary = _Throw.attach

    def attach(held, *, defer):
        first, second = held.owner, held.target
        if first.slot(0x6f) != 0:
            return ordinary(held, defer=defer)
        from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_EBP, UC_X86_REG_XMM4
        native = held.native
        native.put(first.actor + 0x2fc, 'ii', int(first.x), int(first.y + native.floor))
        native.put(first.actor + 0x346, 'H', first.support)
        native.cpu.reg_write(UC_X86_REG_ESI, first.actor)
        native.cpu.reg_write(UC_X86_REG_EBP, native.stack)
        native.cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x400)
        native.cpu.reg_write(UC_X86_REG_XMM4, 0)
        native.run(0x49ba6c, 0x49bb7d)
        # The zero branch after 0049BB7D skips 004978C0: retain the
        # victim's existing position and pose while unlinking the actors.
        held.call(0x497850, second.actor, first.actor)
        first.holding = None
        first.set(9, 0)
        first.body = second.body = None
        if defer:
            first.pending = (first.slot(0xca), first.slot(0xcb))
        else:
            held.call(0x49c7b0, first.actor)
            first.x, y = struct.unpack('<ff', native.cpu.mem_read(first.actor + 0x2f4, 8))
            first.y = y - native.floor
            first.support, = struct.unpack('<H', native.cpu.mem_read(first.actor + 0x346, 2))
        second.x, y = struct.unpack('<ff', native.cpu.mem_read(second.actor + 0x2f4, 8))
        second.y = y - native.floor
        second.support, = struct.unpack('<H', native.cpu.mem_read(second.actor + 0x346, 2))
        second.sign = int(second.slot(0x38))
        second.right = second.sign > 0

    _Throw.attach = attach
    _Throw._zero_selector_release = True
