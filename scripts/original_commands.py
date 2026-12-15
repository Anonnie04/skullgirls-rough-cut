"""Pack one FOIT input condition for the x86 comparison fixtures."""

import struct


def install_condition(cpu, node, condition, *, buffered=False):
    """Write one condition and its predicates in a 1024-byte work area."""
    def put(where, fmt, *values):
        cpu.mem_write(where, struct.pack("<" + fmt, *values))

    steps = node + 32
    end = steps + 28 * len(condition["steps"])
    # Several fighters have seven-step commands. Keep the rejection
    # record and test chain after the complete sequence, including when
    # the caller packs adjacent commands in a single contiguous arena.
    reject = max(node + 208, end)
    tests = reject + 48
    if (condition["buffer"] and not buffered) or not steps < end:
        raise ValueError("Unexpected command layout")
    entries = [(steps + 28 * i, s) for i, s in enumerate(condition["steps"])]
    if condition["reject"]:
        entries.append((reject, condition["reject"]))
    if tests + 36 * sum(len(step["tests"]) for _, step in entries) > node + 1024:
        raise ValueError("Command condition too large")
    put(node, "HH6I", condition["window"], condition["buffer"], condition["flags"], steps, end, end,
        reject if condition["reject"] else 0, 0)
    for address, step in entries:
        put(address, "18BHB3xI", *step["directions"], *step["buttons"], step["hold"],
            step["invert"], tests if step["tests"] else 0)
        for j, (op, comparison, left, other, right) in enumerate(step["tests"]):
            # Records can test the opponent, owner or captured victim
            # (41:0d in Egret Charge) as well as local slots and categories.
            valid = (0, 1, 9, 17, 25, 32, 36, 40, 65, 129, 145, 160)
            if not comparison or left[0] not in valid or right[0] not in valid:
                raise ValueError("Unknown command predicate")
            following = tests + 36 if j + 1 < len(step["tests"]) else 0
            put(tests, "9I", *left, *other, *right, 1, following, op)
            tests += 36
    return node
