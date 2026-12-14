"""Run the original charge command matcher against observed fighter entries."""

from collections import Counter
import struct


def compare_charges(path, load, cpu, entity, history, items, result, stack, stop, failures):
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP

    def put(where, fmt, *values):
        cpu.mem_write(where, struct.pack("<" + fmt, *values))

    def install(index, condition):
        if condition["reject"] or not 2 <= len(condition["steps"]) <= 3 or condition["buffer"]:
            raise ValueError("Unexpected charge command layout")
        node = entity + 0xA000 + index * 512
        steps, tests = node + 32, node + 144
        end = steps + 28 * len(condition["steps"])
        put(node, "HH6I", condition["window"], 0, condition["flags"], steps, end, end, 0, 0)
        for i, step in enumerate(condition["steps"]):
            put(steps + i * 28, "18BHB3xI", *step["directions"], *step["buttons"], step["hold"],
                step["invert"], tests if step["tests"] else 0)
            for j, (op, comparison, left, other, right) in enumerate(step["tests"]):
                if not comparison or left[0] not in (1, 32) or right[0] != 0:
                    raise ValueError("Unknown charge predicate")
                following = tests + 36 if j + 1 < len(step["tests"]) else 0
                put(tests, "9I", *left, *other, *right, 1, following, op)
                tests += 36
        if tests > node + 512:
            raise ValueError("Charge condition too large")
        return node

    # Grounded, no previous hit or cooldown. Reset the jab test's
    # entity and rebuild each input ring in oldest-to-newest order.
    cpu.mem_write(entity, bytes(0x1000))
    put(entity + 5 * 4, "f", 1)
    put(history, "4I", items, items + 64 * 28, items + 64 * 28, 63)
    mirror = (4, 3, 2, 1, 0, 7, 6, 5, 8)
    neutral = bytes([8, 10, 10] + [4] * 15 + [0] * 10)
    names = ("parasoul", "bigband", "cerebella", "umbrella")
    targets = {}
    for name in names:
        stand = next(m for m in load(name) if m["name"] == "Stand")
        for link in stand["transitions"]:
            condition = link["condition"]
            if condition["steps"] and condition["steps"][-1]["hold"]:
                targets.setdefault((name, link["target"]), []).append(condition)
    if len(targets) != 21:
        raise RuntimeError("Unexpected roster of charge moves")
    seen, accepted, mismatches = set(), Counter(), 0
    current = None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        name, *raw = line.split()
        target, right, kind, edge, charge, pause, actual, move = map(int, raw)
        key = (name, target, right, kind, edge, charge, pause)
        if key in seen:
            raise ValueError("Duplicate charge input")
        seen.add(key)
        if (name, target) != current:
            current = (name, target)
            conditions = targets[current]
            commands = [install(i, c) for i, c in enumerate(conditions)]
            primary = conditions[0]["steps"]
            buttons = [i for i, x in enumerate(primary[0]["buttons"][:6]) if x == 2]
            vertical = primary[-1]["directions"][0] == 2
            if not buttons:
                raise RuntimeError("Missing primary charge button")

        def sample(direction, state):
            row = bytearray(neutral)
            row[0] = direction if right else mirror[direction]
            for button in buttons:
                row[3 + button] = row[3 + (7 if button < 3 else 6)] = state
            return bytes(row)

        back, forward = (2, 6) if vertical else (4, 0)
        hold = 3 if kind == 1 else back
        held = 3 if edge else 4
        prefix = [sample(hold, 0 if edge else 4)] + [sample(hold, held)] * (charge - 1)
        if kind == 5:
            prefix[charge // 2] = sample(8, held)
        prefix += [sample(8, held)] * pause
        if kind in (2, 3):
            prefix.append(sample(forward, held))
        finish = (forward, forward, 8, back, 7 if vertical else 1, forward)[kind]
        prefix.append(sample(finish, (0, 1, 3)[edge]))
        cpu.mem_write(items, (neutral * 64 + b"".join(prefix))[-64 * 28:])
        put(entity + 0xE0, "f", 1 if right else -1)
        expected = 0
        for node in commands:
            put(stack, "7I", stop, history, 0, right, entity, result, result + 4)
            cpu.reg_write(UC_X86_REG_ESP, stack)
            cpu.reg_write(UC_X86_REG_ECX, node)
            cpu.emu_start(0x46DC00, stop, count=2000000)
            if cpu.reg_read(UC_X86_REG_EIP) != stop:
                raise RuntimeError("Charge scan did not return")
            if cpu.reg_read(UC_X86_REG_EAX) & 255:
                expected = 1
                break
        accepted[name] += expected
        if actual != expected:
            mismatches += 1
            if len(failures) < 10:
                failures.append(dict(charge=key, original=expected, actual=actual, move=move))
    required = {(n, t, r, k, e, c, p) for n, t in targets for r in (0, 1)
                for k in range(6) for e in range(3) for c in (34, 35, 36, 37, 45, 60)
                for p in (0, 1, 10, 11, 12, 17, 18, 21, 24)}
    if seen != required:
        raise RuntimeError("Incomplete charge inputs")
    return len(seen), accepted, mismatches
