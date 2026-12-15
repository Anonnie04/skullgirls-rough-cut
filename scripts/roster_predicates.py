"""Execute the pinned roster's random frame predicates in the original engine."""

from functools import partial

from filia_reference import UnsupportedTransition


def _match(point, ordinary, condition, *, buffered=False):
    steps = condition["steps"]
    if len(steps) != 1 or not any(e[2][0] == 4 for e in steps[0]["tests"]):
        return ordinary(condition, buffered=buffered)
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP

    step, = steps
    tests = step["tests"]
    if condition["reject"] or condition["buffer"] or len(tests) > 21:
        raise UnsupportedTransition("unexpected random predicate layout")
    native = point.native
    node = point.args
    start, predicates = node + 32, node + 256
    native.put(node, "HH6I", condition["window"], 0, condition["flags"], start, start + 28, start + 28, 0, 0)
    native.put(start, "18BHB3xI", *step["directions"], *step["buttons"], step["hold"],
               step["invert"], predicates)
    for index, (opcode, comparison, left, other, right) in enumerate(tests):
        if not comparison or left[0] not in (1, 4, 32) or right[0] != 0:
            raise UnsupportedTransition("unexpected operand in random predicate")
        address = predicates + index * 36
        following = address + 36 if index + 1 < len(tests) else 0
        # 0048bf30 reads operand 4 by calling 0048be70. Leave the bound
        # untouched so short-circuit evaluation consumes exactly the draws
        # taken by the original, including attempts that fail the test.
        native.put(address, "9I", *left, *other, *right, 1, following, opcode)
    native.put(native.stack, "7I", native.stop, point.history, 0, point.right, point.actor,
               point.results, point.results + 4)
    native.cpu.reg_write(UC_X86_REG_ESP, native.stack)
    native.cpu.reg_write(UC_X86_REG_ECX, node)
    native.run(0x46DC00, native.stop)
    return bool(native.cpu.reg_read(UC_X86_REG_EAX) & 255)


def configure(oracle):
    """Extend only frame checks on actors in this worker, never the global command packer."""
    create = oracle.collision.participants

    def participants(*args):
        actors = create(*args)
        for point in actors:
            if point.tables.arguments[2] in ("cerebella", "umbrella"):
                point.matches = partial(_match, point, point.matches)
        return actors

    oracle.collision.participants = participants
