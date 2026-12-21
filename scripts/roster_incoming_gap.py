"""Supply signed native body separation to point-hit and crossing scripts."""

from functools import partial
import struct


# Point definitions whose incoming descriptor reads slot 14. Keep the cache
# selector in sync with the installed frame, tick and variant inventory.
READERS = {"annie": {120}, "bigband": {170}, "eliza": {142, 191, 193},
           "painwheel": {223, 240}, "robofortune": {114}, "blackdahlia": {133}, "umbrella": {134}}
CROSSINGS = {"valentine": {202, 208, 220, 221, 224, 225}}
CHARACTERS = frozenset(READERS) | frozenset(CROSSINGS)


def reads_gap(script):
    return any([1, 0x14] in expression[2:4] for expression in script)


def affects(case, frames=None, reason=None):
    name = case["character"]
    if name not in CHARACTERS:
        return False
    moves = READERS.get(name, set()) | CROSSINGS.get(name, set())
    if not frames or any(case.get(k) in moves for k in ("primary_target", "expected_move", "source_move")):
        return True
    fields = ("move", "p2_move") if case["opponent"] == name else (("move",) if case["player"] == 1 else ("p2_move",))
    return any(row[field] in moves for row in frames for field in fields)


def install(oracle, *, scoped=False):
    from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP

    scene = oracle.collision
    create = scene.participants
    native = oracle.native
    base = 0x54800000
    native.cpu.mem_map(base, 0x2000)
    settings = {"publish": False}

    def scan(actor, other, select):
        if scoped:
            incoming = (actor.incoming and reads_gap(actor.incoming) and
                        other.tables.arguments[2] in READERS)
            crossing = actor.current in CROSSINGS.get(actor.tables.arguments[2], ())
            if not incoming and not crossing:
                return select()
        # 004981D0 reads machine state beyond the distance fields.
        # Isolate it in two scratch actors and copy out only slot 14.
        for point, ptr in ((actor, base), (other, base + 0x1000)):
            native.cpu.mem_write(ptr, bytes(0x400))
            y = point.y + native.floor
            native.put(ptr + 0x2F4, "ffii", point.x, y, int(point.x), int(y))
            native.put(ptr + 0xE0, "f", point.sign)
            native.put(ptr + 0x290, "ff", point.slot(0xA4), point.slot(0xA5))
            boxes = scene.geometry(point)[2]
            native.put(ptr + 0x3C4, "4i", *(boxes[0] if boxes else (0, 0, 0, 0)))
        native.put(base + 0x2D8, "I", base + 0x1000)
        native.cpu.reg_write(UC_X86_REG_ECX, base)
        native.cpu.reg_write(UC_X86_REG_ESP, native.stack)
        native.run(0x4981D0, 0x4983DA)
        if settings["publish"]:
            distance, = struct.unpack("<f", native.cpu.mem_read(base + 0x50, 4))
            actor.set(0x14, distance)
        return select()

    def pair(*args):
        first, second = create(*args)
        first.select = partial(scan, first, second, first.select)
        second.select = partial(scan, second, first, second.select)
        return first, second

    scene.participants = pair
    return settings


def configure(oracle):
    if getattr(oracle.collision, "_incoming_gap", False):
        return
    settings = install(oracle, scoped=True)
    settings["publish"] = True
    oracle.collision._incoming_gap = True
