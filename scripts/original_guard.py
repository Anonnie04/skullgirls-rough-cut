"""Evaluate guard commands, timers, attack heights and pushblock motion."""

import struct
from functools import lru_cache


def jump_guards(moves):
    names = ("JumpRise_N", "JumpFall", "JumpFall_Loop")
    records = {m["name"]: m["tick"] for m in moves if m["name"] in names}
    if set(records) != set(names) or not all(records.values()):
        raise RuntimeError("Missing jump guard record")
    return records


def block_guards(moves):
    names = ("s.BlockStunStart", "c.BlockStunStart", "s.BlockStun_High", "c.BlockStun_Low", "s.BlockStun_Mid")
    return {m["name"]: m for m in moves if m["name"] in names}


def make_guard(cpu, entity, scratch, stack, done):
    # The caller supplies the verified image and a 32 KiB scratch area.
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EDI,
                                   UC_X86_REG_EIP, UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_XMM1)
    node, steps, tests, history, samples, out, settings, hit = (scratch + 4096 * i for i in range(8))
    cpu.mem_write(history, struct.pack("<4I", samples, samples + 64 * 28, samples + 64 * 28, 63))
    cpu.mem_write(samples, bytes([8, 10, 10] + [4] * 15 + [0] * 10) * 64)

    def word(address, value):
        cpu.mem_write(address, struct.pack("<I", value))

    def put(slot, value):
        cpu.mem_write(entity + slot * 4, struct.pack("<f", value))

    def run(start, end):
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_ESP, stack - 0x800)
        cpu.emu_start(start, end, count=1200)
        if cpu.reg_read(UC_X86_REG_EIP) != end:
            raise RuntimeError("The original guard check did not finish")

    @lru_cache(maxsize=None)
    def automatic(facing, height, block_type):
        # FUN_00499050 after the Always Block branch. The dummy tries
        # both directions to account for being turned away from the point.
        put(0x38, facing)
        cpu.reg_write(UC_X86_REG_EDI, entity)
        cpu.reg_write(UC_X86_REG_ESI, settings)
        cpu.reg_write(UC_X86_REG_XMM1, 0)
        word(settings + 0x34, block_type)
        word(settings + 0x28, 0)
        word(stack + 8, hit)
        cpu.mem_write(hit + 0x13, bytes([height]))
        run(0x4992D5, 0x49933F)
        return struct.unpack("<2I", cpu.mem_read(stack - 0x24, 8))

    def matches(condition, facing):
        if condition["window"] != 1 or len(condition["steps"]) != 1 or condition["reject"]:
            raise ValueError("Unexpected guard condition")
        step, = condition["steps"]
        cpu.mem_write(node, struct.pack("<HH6I", 1, condition["buffer"], condition["flags"],
                                        steps, steps + 28, steps + 28, 0, 0))
        cpu.mem_write(steps, struct.pack("<18BHB3xI", *step["directions"], *step["buttons"],
                                         step["hold"], step["invert"], tests if step["tests"] else 0))
        for i, (op, comparison, left, other, right) in enumerate(step["tests"]):
            orientation = left == [1, 0x38] and right == [1, 0x17]
            timer = left in ([1, 4], [1, 0x34]) and right[0] == 0
            if not comparison or not (orientation or timer):
                raise ValueError("Unexpected guard orientation check")
            following = tests + (i + 1) * 36 if i + 1 < len(step["tests"]) else 0
            cpu.mem_write(tests + i * 36, struct.pack("<9I", *left, *other, *right, 1, following, op))
        cpu.mem_write(stack, struct.pack("<7I", done, history, 0, int(facing > 0), entity, out, out + 4))
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.reg_write(UC_X86_REG_ECX, node)
        cpu.emu_start(0x46DC00, done, count=10000)
        if cpu.reg_read(UC_X86_REG_EIP) != done:
            raise RuntimeError("The original input matcher did not return")
        return bool(cpu.reg_read(UC_X86_REG_EAX) & 255)

    def configure_followup(record, prior, freeze, window, child):
        # Supply the active guard categories for 004a3d20.
        move, tags, sentinel = settings + 0x100, settings + 0x200, settings + 0x300
        word(entity + 0x2EC, move)
        categories = record["categories"]
        cpu.mem_write(tags, struct.pack("<" + "I" * len(categories), *categories))
        cpu.mem_write(move + 0x20, struct.pack("<II", tags, tags + len(categories) * 4))
        word(0xC60314, sentinel)
        cpu.mem_write(sentinel, struct.pack("<IIIxB", sentinel, sentinel, sentinel, 1))
        put(4, prior)
        put(0x34, freeze)
        put(0x2C, window)
        word(hit + 0x6C, 0 if child else 0x3F800000)

    def clock(entry, prior, freeze, child, age, evaluate):
        # BlockStunStart writes 2c from the first descriptor's height and
        # freeze. A non-point source reverses the sign via the contact link.
        from unicorn.x86_const import UC_X86_REG_XMM2
        put(4, prior)
        put(0x34, freeze)
        put(0x2C, 0)
        previous = struct.unpack("<I", cpu.mem_read(entity + 0x2E0, 4))[0]
        word(previous + 0x6C, 0 if child else 0x3F800000)
        script = entry["frames"][0]["script"]
        start = max(i for i, e in enumerate(script) if e[4] == [0x19, 0x42]) + 1
        for e in script[start:]:
            evaluate(e)
        cpu.reg_write(UC_X86_REG_EDI, entity)
        cpu.reg_write(UC_X86_REG_ESI, entity)
        cpu.reg_write(UC_X86_REG_XMM1, 0)
        cpu.reg_write(UC_X86_REG_XMM2, 0x3F800000)
        cpu.mem_write(entity + 0x366, bytes([64]))
        for i in range(age):
            if i < freeze:
                cpu.reg_write(UC_X86_REG_ECX, 1)
                run(0x499A61, 0x499AB2)
            run(0x498ED1, 0x498EFF)
        return tuple(struct.unpack("<f", cpu.mem_read(entity + 4 * slot, 4))[0] for slot in (0x34, 0x2C))

    # Compute both category hashes before the original repeat-contact test.
    run(0x41DC50, 0x41DC64)
    run(0x41DC70, 0x41DC84)

    def guard(tick, facing, toward, height, control, evaluate, followup=None):
        # 0..8 are physical world directions. 9..11 use the three
        # automatic block type selections with Always Block enabled.
        directions = (control,) if control < 9 else automatic(facing, height, control - 9)
        put(0x17, toward)
        put(0x38, facing)
        put(0x3C, 0)
        if followup:
            configure_followup(*followup)
        frame = tick["frame"]
        parts = [dict(condition=tick["condition"], script=frame["script"]), *frame["variants"]]
        for direction in directions:
            cpu.mem_write(samples + 63 * 28, bytes([direction]))
            for part in parts:
                for expression in part["script"]:
                    if expression[4] == [1, 0x3C] and matches(part["condition"], facing):
                        evaluate(expression)
        # 0049e470 tests the active guard mask and the entity's block
        # enable flag before choosing a hit or block response.
        word(stack + 8, entity)
        word(stack - 0x50, height)
        # Both kinds of guard use the same code range. A fresh guard
        # has no follow-up timer. Keeping a single stop address prevents
        # cached blocks from running beyond the end of this check.
        if not followup:
            put(0x2C, 0)
        word(stack - 0x10, hit)
        word(stack - 0x2C, 0)
        cpu.mem_write(entity + 0x366, bytes([64]))
        run(0x49F018, 0x49F0DB)
        return int(cpu.mem_read(stack - 0x12, 1)[0])

    return guard, clock


def push_records(moves):
    return {m["name"]: m for m in moves if m["name"][1:].startswith(".PushBlock")}


def push_frames(cpu, entity, owner, stack, records, side, stance, freeze, put, get, evaluate):
    """Step the installed push records, including the x86 displacement accumulator."""
    from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EDI, UC_X86_REG_EIP,
                                   UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_XMM1, UC_X86_REG_XMM2)

    def run(start, end):
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_ESP, stack - 0x800)
        cpu.reg_write(UC_X86_REG_EDI, entity)
        cpu.reg_write(UC_X86_REG_ESI, entity)
        cpu.reg_write(UC_X86_REG_ECX, 1)
        cpu.reg_write(UC_X86_REG_XMM1, 0)
        cpu.reg_write(UC_X86_REG_XMM2, 0x3F800000)
        cpu.emu_start(start, end, count=1200)
        if cpu.reg_read(UC_X86_REG_EIP) != end:
            raise RuntimeError("Pushblock step did not finish")

    def execute(script):
        for e in script:
            evaluate(e)

    def matches(condition):
        step, = condition["steps"]
        return all(evaluate(e) for e in step["tests"])

    prefix = "scj"[stance] + ".PushBlock"
    start, body, end = (records[prefix + suffix] for suffix in ("_Start", "", "_End"))
    exit_link, = [link for link in body["transitions"] if link["target"] == end["index"]]
    cpu.mem_write(entity, bytes(0x2D0))
    cpu.mem_write(entity + 0x366, bytes([64]))
    cpu.mem_write(entity + 0x37C, struct.pack("<I", owner))
    cpu.mem_write(owner + 0x328, bytes(8))
    put(entity, 0x17, side * 2 - 1)
    put(entity, 0x34, freeze)
    put(entity, 0x35, 33 if freeze else 4)
    while get(0x34) > 0:
        run(0x499A61, 0x499AB2)
        yield (get(0x34), get(0x35), 0, 0, 0, 0)

    entry, = start["frames"]
    execute(entry["script"])
    # This trace starts after the original block. There is no fresh
    # contact and no special actor attached to the source relation.
    setup, = [part for part in entry["variants"] if not part["condition"]["steps"][0]["tests"]]
    execute(setup["script"])
    if not get(0x3A) or start["successor"] != body["index"]:
        raise ValueError("Unexpected pushblock entry")
    frames = iter(body["frames"])
    tick = body["tick"]
    remaining = pose = 0
    for _ in range(64):
        while not remaining:
            frame = next(frames)
            put(entity, 0x3A, 0)
            execute(frame["script"])
            if get(0x3A):
                continue
            remaining = frame["ticks"]
            if frame["sprites"][1] > 1:
                pose = frame["sprites"][1]
        remaining -= 1
        execute(body["script"])
        if matches(tick["condition"]):
            execute(tick["frame"]["script"])
        run(0x49BF24, 0x49BFC9)
        run(0x498EFF, 0x498F2C)
        leaving = matches(exit_link["condition"])
        if leaving:
            execute(end["frames"][0]["script"])
        yield (get(0x34), get(0xA8), get(0x5F), get(0x328 // 4, owner), pose, get(0x8A))
        if leaving:
            return
    raise RuntimeError("No pushblock exit")
