"""Check Wish Maker's invisible grab, attachment and follow-up protection."""

import struct


def expressions(put, base, script):
    for i, (opcode, compare, left, other, dest) in enumerate(script):
        following = base + (i + 1) * 36 if i + 1 < len(script) else 0
        put(base + i * 36, "9I", *left, *other, *dest, int(compare), following, opcode)
    return base if script else 0


def install_capture_link(cpu, a, b, put, hit, condition):
    """Install Throw_Stun and the attacker's one-step capture transition."""
    if condition["reject"] or condition["window"] != 1:
        raise ValueError("Unsupported capture link")
    step, = condition["steps"]
    move, success, node, steps = (a + i for i in (0x600, 0xB00, 0xC00, 0xC40))
    put(a + 0x504, "f", hit["minimum_scaling"])
    put(a + 0x524, "I", expressions(put, a + 0x2C00, hit["scripts"][2]))
    put(b + 0x330, "I", b + 0x1000)
    put(b + 0x12FC, "I", b + 0x600)
    put(b + 0x718, "H", 1)
    put(move + 12, "I", move)
    put(a + 0x3A8, "I", 2)
    put(a + 0x394, "III", a + 0xA00, a + 0xA04, a + 0xA04)
    put(a + 0x330, "I", a + 0x1000)
    put(success + 12, "II", success, move + 80)
    put(a + 0x718, "H", 1)
    put(a + 0x1300, "I", a + 0x1200)
    put(a + 0x137C, "i", -1)
    put(move + 2, "HII", 1, a + 0xBC0, a + 0xBD0)
    put(a + 0xBC0, "I", success)
    put(a + 0xBD0, "I", node)
    put(node, "HH6I", 1, condition["buffer"], condition["flags"], steps, steps + 28, steps + 28, 0, 0)
    put(steps, "18BHB3xI", *step["directions"], *step["buttons"], step["hold"], step["invert"],
        expressions(put, a + 0xC80, step["tests"]))
    put(a + 0x3B4, "4I", a + 0x2050, a + 0x2750, a + 0x2750, 63)
    cpu.mem_write(a + 0x2050, bytes([8, 10, 10] + [4] * 15 + [0] * 10) * 64)
    return success


def compare_wishes(path, load, cpu, a, b, stack, put, read, entity, contact, failures):
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EIP, UC_X86_REG_ESP

    table = load("umbrella")["children"][69]
    probe, entry, loop = (table["moves"][i] for i in (1, 2, 4))
    hit = next(f["hit"] for f in probe["frames"] if f["hit"])
    desc = [hit[k] for k in ("stun", "damage", "chip", "stop", "reaction", "height",
                              "strength", "hit_flags", "extra_flags", "meter")] + hit["responses"]
    transition, = probe["transitions"]
    condition = transition["condition"]
    if transition["target"] != 2:
        raise RuntimeError("Unexpected Wish Maker link")
    attach = entry["tick"]["frame"]
    scaling, = [e for part in loop["tick"]["frame"]["variants"] for e in part["script"]
                if e[4] == [0x41, 0x53]]

    def evaluate(expr, body):
        slot, done = a + 0x3000, stack + 0x1000
        expressions(put, slot, [expr])
        put(stack, "II", done, body)
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.reg_write(UC_X86_REG_ECX, slot)
        cpu.emu_start(0x48CE00 if expr[1] else 0x48C260, done, count=5000)
        if cpu.reg_read(UC_X86_REG_EIP) != done:
            raise RuntimeError("Wish Maker expression did not return")
        return bool(cpu.reg_read(UC_X86_REG_EAX) & 255)

    def install(side, right, blocked, airborne, mask, freeze, stun, alternate):
        # Use overlapping rectangles on the observed contact tick. Include
        # the original descriptor tests for point status and projectile type.
        entity(a, 1 + side, iter([90, 120, right, 5, 20, 0, 1, 0] + desc + [1, -100, 0, -20, 30]), True)
        entity(b, 2 - side, iter([100, 120, 1 - right, 1, 1, 0, 0, mask] + [0] * 15))
        put(b + 0x2D4, "II", b, a + 0x1000)
        put(b + 0x6C, "f", 1)
        put(b + 0x14, "f", 1 - airborne)
        put(b + 0xF8, "f", 2)
        put(b + 0xF0, "f", 3 if blocked else 0)
        put(b + 0xD0, "ff", freeze, stun)
        put(b + 0x366, "B", 64)
        put(b + 0x378, "I", 0)
        put(b + 0x364, "B", 0)
        put(b + 0x874, "III", b + 0x900, b + 0x910, b + 0x910)
        put(b + 0x900, "4i", -30, 10, -25, 25)
        success = install_capture_link(cpu, a, b, put, hit, condition)
        # Use the measured alternate-pose flag. Its random choice and
        # the decorative spawns are outside this comparison.
        script = entry["frames"][1]["variants"][1]["script"] if alternate else []
        script = script + attach["script"] + attach["variants"][0]["script"]
        put(a + 0x70C, "I", expressions(put, a + 0x2900, script))
        return success

    guards, trials = {}, set()
    grabs = 0
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        name, *fields = line.split()
        side, right, mode, hit_tick, probe_tick, capture, end, interrupt, prior, stop, stun = map(int, fields[:11])
        mask, scale, pose = map(float, fields[11:14])
        key = (name, side, right, mode)
        if key in trials or hit_tick < 0 or probe_tick != hit_tick + 1:
            raise ValueError("Unexpected Wish Maker sequence")
        trials.add(key)
        if name not in guards:
            thrown = next(v for v in load(name)["moves"] if v["name"] == "Throw_Stun")
            guards[name], = [part for part in thrown["tick"]["frame"]["variants"]
                             if any(e[4] == [1, 0x3D] for e in part["script"])]
        alternate = int(fields[18])
        if alternate and name != "blackdahlia":
            raise RuntimeError("Unexpected alternate capture pose")
        success = install(side, right, mode == 1, False, 0, prior - 1, stun if mode == 1 else 0, alternate)
        ok, _, _ = contact(a, b, capture=True)
        grabs += ok
        if ok:
            if read(a + 0x2EC, "I")[0] != success:
                raise RuntimeError("Original capture link did not enter Throw_Success")
            check, = guards[name]["condition"]["steps"][0]["tests"]
            if not evaluate(check, b):
                raise RuntimeError("Missing capture flag")
            for expression in guards[name]["script"]:
                evaluate(expression, b)
            if evaluate(check, b):
                raise RuntimeError("Capture flag was not consumed")
            evaluate(scaling, a)
        expected = (ok, *read(b + 0xD0, "ff"), read(b + 0xF4, "f")[0],
                    read(b + 0x14C, "f")[0] if ok else 0, read(a + 0x1BC, "f")[0])
        actual = (int(capture == probe_tick), stop, stun, mask, scale, pose)
        if struct.pack('<6f', *actual) != struct.pack('<6f', *expected):
            failures.append(dict(wish=key, original=expected, runtime=actual))
    required = {(n, s, r, m) for n in guards for s in (0, 1) for r in (0, 1) for m in (0, 1, 2)}
    if len(guards) != 18 or trials != required or grabs != 144:
        raise RuntimeError("Incomplete Wish Maker coverage")
    return len(trials), grabs
