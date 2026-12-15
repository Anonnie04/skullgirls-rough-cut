"""Opt-in execution adapter for RosterReference. No simulated state is reused."""

import ctypes
from functools import cache
import mmap
import struct
import threading
import time
import weakref

from filia_reference import _Engine
from roster_reference import RosterReference


def _watch(ref):
    # Counting every x86 instruction makes the hot command scan expensive.
    # Stop a stuck call from another thread instead. Do not accept a result
    # from an interrupted worker, even if the return PC happens to match.
    previous = None
    while True:
        time.sleep(2)
        cpu = ref()
        if cpu is None:
            return
        current = cpu.running
        if current is not None and previous is current:
            cpu.expired = True
            cpu.stop()
            return
        previous = current
        del cpu


class _Arena:
    """Back only the fixture's existing scratch arena with shared host bytes.

    Original code, globals and the move definitions retain their original
    Unicorn mappings. Every emulated read and write sees the same memory
    immediately, including pointer tables and stack changes.
    """
    base = 0x2000000
    size = 0xB0000

    def __init__(self, cpu):
        from unicorn import UC_PROT_ALL
        self.cpu = cpu
        self.mem_map = cpu.mem_map
        self.reg_read = cpu.reg_read
        self.reg_write = cpu.reg_write
        self.start = cpu.emu_start
        self.stop = cpu.emu_stop
        self.running = None
        self.expired = False
        # Register type depends only on architecture and register number.
        # Use the original library for every value conversion and access.
        if hasattr(cpu, "_select_reg_class"):
            cpu._select_reg_class = cache(cpu._select_reg_class)
        self.data = mmap.mmap(-1, self.size)
        self.data[:] = cpu.mem_read(self.base, self.size)
        ptr = ctypes.addressof(ctypes.c_ubyte.from_buffer(self.data))
        cpu.mem_unmap(self.base, self.size)
        cpu.mem_map_ptr(self.base, self.size, UC_PROT_ALL, ptr)
        threading.Thread(target=_watch, args=(weakref.ref(self),), daemon=True).start()

    def emu_start(self, begin, until, timeout=0, count=0):
        if self.expired:
            raise RuntimeError("Previous x86 call timed out")
        self.running = object()
        try:
            self.start(begin, until, timeout)
        finally:
            self.running = None
        if self.expired:
            raise RuntimeError(f"x86 call at {begin:#x} timed out")

    def mem_read(self, address, size):
        offset = address - self.base
        if 0 <= offset and offset + size <= self.size:
            return self.data[offset:offset + size]
        return self.cpu.mem_read(address, size)

    def mem_write(self, address, value):
        offset = address - self.base
        if 0 <= offset and offset + len(value) <= self.size:
            self.data[offset:offset + len(value)] = value
        else:
            self.cpu.mem_write(address, value)


class _FastEngine(_Engine):
    def __init__(self, native, arena):
        self.__dict__.update(vars(native))
        self.cpu = arena

    def put(self, address, fmt, *values):
        offset = address - self.cpu.base
        if 0 <= offset < self.cpu.size:
            struct.pack_into("<" + fmt, self.cpu.data, offset, *values)
        else:
            self.cpu.mem_write(address, struct.pack("<" + fmt, *values))


class FastRosterReference(RosterReference):
    """Same paired frame generator with a watchdog and mapped scratch memory."""
    def __init__(self, exe, dump, data, module_dir=None):
        super().__init__(exe, dump, data, module_dir=module_dir)
        arena = _Arena(self.native.cpu)
        self.native = self.tables.native = self.collision.native = _FastEngine(self.native, arena)
        self.collision.cpu = arena
