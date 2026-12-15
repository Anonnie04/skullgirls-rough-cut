"""Per-actor dynamic move categories for Annie and Marie in the x86 fixture."""

from functools import partial
import struct

from filia_reference import UnsupportedTransition, _Trial


BASE = 0x19000000
SIZE = 0x40000


def _registry(actors):
    """Prepare empty category vectors for the two levels of native map lookup.

    FUN_0069DD30 allocates on first use. The offline image has no CRT heap.
    Provide storage for the known actors and definitions, and let the
    original insert, remove and search the actual tags. Recopy the pristine
    bytes on reset so a previous stream cannot affect the next one.
    """
    data = bytearray(SIZE)
    cursor = 0

    def reserve(length):
        nonlocal cursor
        address = BASE + cursor
        cursor += length
        if cursor > SIZE:
            raise ValueError("Dynamic category arena exhausted")
        return address

    def put(address, fmt, *args):
        struct.pack_into("<" + fmt, data, address - BASE, *args)

    def tree(keys, values):
        sentinel = reserve(32)
        nodes = [reserve(32) for _ in keys]

        def insert(start, end, parent):
            if start >= end:
                return sentinel
            middle = (start + end) // 2
            address, key = nodes[middle], keys[middle]
            left = insert(start, middle, address)
            right = insert(middle + 1, end, address)
            put(address, "3IHHI", left, parent, right, 1, 0, key)
            put(address + 20, "3I", *values(key))
            return address

        root = insert(0, len(keys), sentinel)
        put(sentinel, "3IH", nodes[0], root, nodes[-1], 0x101)
        return sentinel, len(keys), 0

    def empty_vector(_):
        start = reserve(64)
        return start, start, start + 64

    root, size, _ = tree(sorted(actors), lambda actor: tree(sorted(actors[actor]), empty_vector))
    return bytes(data[:cursor]), root, size


def _dispatch(point, script):
    for opcode, _, source, operand, _ in script:
        if opcode >= 118 and (opcode not in (118, 119) or source != [1, 0x27] or operand[0] != 36):
            raise UnsupportedTransition(f"unmodeled category callback in {point.move['name']}")
    _Trial.dispatch(point, script)


def configure(oracle):
    """Install registry storage only for affected tables in this worker."""
    create = oracle.collision.participants
    templates = {}
    native = oracle.native
    original = bytes(native.cpu.mem_read(0xC60314, 8))

    def participants(*args):
        if templates:
            # No state from a preceding Annie or Marie case belongs to
            # the next pair, including when it has no dynamic categories.
            native.cpu.mem_write(0xC60314, original)
        pair = create(*args)
        affected = [p for p in pair if p.tables.arguments[2] in ("annie", "marie")]
        if affected:
            if not templates:
                native.cpu.mem_map(BASE, SIZE)
            key = tuple((p.actor, p.tables.index) for p in affected)
            if key not in templates:
                templates[key] = _registry({p.actor: p.tables.definitions for p in affected})
            data, root, size = templates[key]
            native.cpu.mem_write(BASE, data)
            native.put(0xC60314, "II", root, size)
            for p in affected:
                p.dispatch = partial(_dispatch, p)
        return pair

    oracle.collision.participants = participants
