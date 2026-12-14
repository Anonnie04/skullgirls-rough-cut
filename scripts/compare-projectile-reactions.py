"""Check projectile reactions and both meter totals with the installed x86 evaluator."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

from original_guard import block_guards, jump_guards, make_guard, push_frames, push_records
from original_life import settle_life
from original_recoil import recoil_frames, recoil_table


VERIFIED = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def descriptor(tables, move, child, hold):
    # The descriptor remains active after the spawn or choice record.
    if child == 32:
        # Napalm Shot setup stores heavy, medium and light in that order.
        table = tables["parasoul"]
        record = 3 if move == 211 else 2
        index = 212 - move
    else:
        table = tables["peacock"]
        record = {0: 3, 120: 18, 239: 40}[hold] if child == 33 else 0
        index = 0
    frames = table["children"][child]["moves"][record]["frames"]
    return [v["hit"] for f in frames for v in [f] + f["variants"] if v.get("hit")][index]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("exe", "runner", "data", "dump", "module-dir", "report", "roster-runner", "deflector-runner",
                   "ringlet-trace", "parry-trace", "air-guard-trace", "air-shots-trace", "strings-trace",
                   "pushblock-trace", "recoil-trace", "lenny-trace"):
        parser.add_argument("--" + option, type=Path, required=option in ("exe", "runner", "data"))
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EIP,
                                   UC_X86_REG_ESP, UC_X86_REG_MXCSR)

    image = args.exe.read_bytes()
    if hashlib.sha256(image).hexdigest() != VERIFIED:
        parser.error("The executable differs from the verified comparison build")
    pe = pefile.PE(data=image)
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    base = pe.OPTIONAL_HEADER.ImageBase
    cpu.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
    cpu.mem_write(base, pe.get_memory_mapped_image())
    victim, node, source, stack, done = 0x2000000, 0x2001000, 0x2002000, 0x2010000, 0x2018000
    cpu.mem_map(victim, 0x20000)
    cpu.reg_write(UC_X86_REG_MXCSR, 0x1F80)
    cpu.mem_write(victim + 0x2E0, struct.pack("<I", source))
    owner_point = 0x2003000
    cpu.mem_write(victim + 0x2D8, struct.pack("<I", owner_point))
    cpu.mem_write(owner_point + 0x2D8, struct.pack("<I", victim))

    def put(address, slot, value):
        cpu.mem_write(address + 4 * slot, struct.pack("<f", value))

    def get(slot, entity=victim):
        return struct.unpack("<f", cpu.mem_read(entity + 4 * slot, 4))[0]

    def evaluate(expression):
        opcode, comparison, left, other, right = expression
        cpu.mem_write(node, struct.pack("<9I", *left, *other, *right, comparison, 0, opcode))
        cpu.mem_write(stack, struct.pack("<II", done, victim))
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.reg_write(UC_X86_REG_ECX, node)
        cpu.emu_start(0x48CE00 if comparison else 0x48C260, done, count=5000)
        if cpu.reg_read(UC_X86_REG_EIP) != done:
            raise RuntimeError("The original expression did not return")
        return bool(cpu.reg_read(UC_X86_REG_EAX) & 255)

    def reaction(moves, hit, blocked, owner, facing, saved_direction, meter, stance="s", scale=1, vertical=None,
                 self_side=None):
        cpu.mem_write(victim, bytes(0x2D0))
        cpu.mem_write(source, bytes(0x2D0))
        put(owner_point, 0x42, meter[0])
        for slot, value in ((5, stance != "j"), (6, not blocked), (7, blocked), (0x17, -owner), (0x1B, 1),
                            (0x40, 10000), (0x42, meter[1]), (0x59, hit["meter"]), (0x5C, hit["meter"]),
                            (0x53, scale), (0x9F, vertical or 0), (0x34, hit["stop"]), (0x35, hit["stun"])):
            put(victim, slot, value)
        put(source, 0x38, facing)
        put(source, 0xAF, saved_direction)
        if self_side is not None:
            put(source, 0x19, self_side + 1)
            put(victim, 0x19, self_side + 1)
            put(victim, 0x41, 10000)
            put(victim, 0x54, hit["damage"])
            put(victim, 0x56, hit["chip"])
            # Peacock cannot trigger the other character's chip bonus.
            cpu.mem_write(victim + 0xBC, struct.pack("<I", 0x9743DB55))
        label = stance + (".BlockStunStart" if blocked else ".Hit")
        entry = next(m for m in moves if m["name"] == label)
        # FUN_0049a7f0 executes the incoming descriptor before the frame
        # script when its low flag is set. Slot 0x19:42 follows two opponent
        # pointers back to the victim. Slot 0x11:42 belongs to the attacker.
        # The first non-block record initializes AC and AA. In particular,
        # the zero-meter Argus descriptor suppresses the attacker's gain
        # before its incoming script changes 59 on hit.
        watched = ([1, 0x9E], [1, 0x9F], [1, 0x34], [1, 0x35])
        awards = ([0x19, 0x42], [0x11, 0x42])
        pending = True
        for frame in entry["frames"]:
            if pending and frame["flags"] & 1:
                for e in hit["scripts"][0 if stance == "j" else 1]:
                    if e[4][0] in (1, 0x19, 0x11):
                        evaluate(e)
                pending = False
            script = frame["script"]
            # Run the contiguous meter calculation from the first read of
            # the descriptor gain through the last team write. Skip unrelated
            # health, sound, category, and event processing.
            first = next((i for i, e in enumerate(script) if e[2] == [1, 0x59]), len(script))
            last = max((i for i, e in enumerate(script) if e[4] in awards), default=-1)
            for i, e in enumerate(script):
                life_write = self_side is not None and e[4][0] == 1 and e[0] != 0x26
                if life_write or first <= i <= last or e[4] in watched + ([1, 0x38], [1, 0xAC], [1, 0xAA]):
                    evaluate(e)
            for variant in frame["variants"]:
                tests = [e for step in variant["condition"]["steps"] for e in step["tests"]]
                if not any(e[4] in watched + awards for e in variant["script"]) and not any(
                        e[2] == [1, 0x59] for e in tests):
                    continue
                if all(evaluate(e) for e in tests):
                    for e in variant["script"]:
                        evaluate(e)
        if pending:
            raise RuntimeError("Missing incoming script flag")
        values = [int(get(0x38) > 0), get(0x9E) * get(0x38), get(0x34), get(0x35),
                  hit["chip" if blocked else "damage"], get(0x42, owner_point), get(0x42)]
        if vertical is not None:
            values.append(get(0x9F))
        return values

    data = str(args.data.resolve())
    runner = args.runner.resolve()
    dump = args.dump or runner.with_name("skullgirls-foit-dump" + runner.suffix)

    def load(name):
        return json.loads(subprocess.check_output([str(dump), data, name], timeout=60))

    tables = {name: load(name) for name in ("peacock", "parasoul")}
    output = subprocess.run([str(runner), data, "--guarded-projectiles"], text=True,
                            capture_output=True, check=True, timeout=180).stdout
    counts = Counter()
    failures = []
    seen = set()
    for line in output.splitlines():
        fields = line.split()
        move, child, hold, right, guard, facing, saved, *actual = map(int, fields[:12])
        before = list(map(float, fields[12:14]))
        current = list(map(float, fields[14:]))
        if len(actual) != 5 or len(before) != 2 or len(current) != 2:
            raise RuntimeError("Incomplete meter or reaction data")
        side = "parasoul" if child == 32 else "peacock"
        victim_moves = tables["peacock" if side == "parasoul" else "parasoul"]["moves"]
        hit = descriptor(tables, move, child, hold)
        expected = reaction(victim_moves, hit, guard in (1, 2), 1 if right else -1, facing, saved, before)
        counts[side] += 1
        seen.add((move, hold, right, guard))
        if actual != expected[:5] or struct.pack("<ff", *current) != struct.pack("<ff", *expected[5:]):
            failures.append(dict(case=line, original=expected))
    if counts != {"peacock": 32, "parasoul": 12} or len(seen) != 44:
        raise RuntimeError("Incomplete projectile reaction samples")
    meter_cases = set()
    defenders = Counter()
    guard_records, block_records, push_tables, recoil_tables = {}, {}, {}, {}
    if args.roster_runner:
        # Isolated record tests, separate from the 44 live contacts above.
        output = subprocess.run([str(args.roster_runner.resolve()), data, "--contact-meter"],
                                text=True, capture_output=True, check=True, timeout=240).stdout
        jab = next(f["hit"] for f in load("filia")["moves"][97]["frames"] if f["hit"])
        previous = None
        for line in output.splitlines():
            name, child, stance, block, *numbers = line.split()
            if name != previous:
                raw = tables[name] if name in tables else load(name)
                moves = raw["moves"]
                if args.recoil_trace:
                    recoil_tables[name] = recoil_table(raw)
                if args.air_guard_trace:
                    guard_records[name] = jump_guards(moves)
                if args.strings_trace:
                    block_records[name] = block_guards(moves)
                if args.pushblock_trace:
                    push_tables[name] = push_records(moves)
                previous = name
            hit = jab if child == "0" else descriptor(tables, 0, int(child), 0)
            start, defense, scale, point, target = map(float, numbers)
            raw = reaction(moves, hit, bool(int(block)), 1, 1, 1, [start, defense], stance, scale)
            expected = [min(500, max(0, v)) for v in raw[-2:]]
            defenders[name] += 1
            meter_cases.add((name, child, stance, block, start, defense, scale))
            if struct.pack("<ff", point, target) != struct.pack("<ff", *expected):
                failures.append(dict(case=line, original=expected))
        if len(defenders) != 18 or set(defenders.values()) != {210} or len(meter_cases) != 3780:
            raise RuntimeError("Incomplete contact meter samples")
    deflections = set()
    repeats = set()
    outcomes = set()
    counter_hits = Counter()
    if args.deflector_runner:
        bella = load("cerebella")
        links = [link for link in bella["moves"][182]["transitions"] if link["target"] in (245, 183)]
        repeat = bella["children"][2]["moves"][1]["tick"]["frame"]["hit"]["scripts"][2]
        if [link["target"] for link in links[:5]] != [245, 245, 245, 245, 183]:
            raise RuntimeError("Unexpected s.Reflect response order")
        # 491b40 follows the incoming entity's definition to its indexed
        # move, then checks that move's categories and the dynamic map.
        definition, index, move, categories = 0x2004000, 0x2005000, 0x2006000, 0x2007000
        sentinel = 0x2008000
        cpu.mem_write(0xC60314, struct.pack("<I", sentinel))
        cpu.mem_write(sentinel, struct.pack("<IIIxB", sentinel, sentinel, sentinel, 1))
        cpu.mem_write(source + 0x2D0, bytes([1]))
        cpu.mem_write(source + 0x330, struct.pack("<I", definition))
        cpu.mem_write(definition + 0x2EC, struct.pack("<I", index))
        cpu.mem_write(index, struct.pack("<II", index + 4, move))
        put(source, 0x27, 0)
        output = subprocess.run([str(args.deflector_runner.resolve()), data, "--deflector-links"],
                                text=True, capture_output=True, check=True, timeout=90).stdout
        for line in output.splitlines():
            kind, *fields = line.split()
            values = list(map(int, fields))
            if kind == "link":
                incoming, timer, projectile, flags, counter, actual = values
                deflections.add(tuple(values[:-1]))
                tags = [tag for bit, tag in enumerate((0x4E96594D, 0x466C0CC7)) if flags & (1 << bit)]
                cpu.mem_write(categories, struct.pack("<" + "I" * len(tags), *tags) if tags else bytes(8))
                cpu.mem_write(move + 0x20, struct.pack("<II", categories, categories + 4 * len(tags)))
                put(source, 0x90, projectile)
                put(victim, 6, incoming)
                put(victim, 0xA8, timer)
                put(victim, 0x5E, counter)
                expected = 182
                for link in links[:5]:
                    step, = link["condition"]["steps"]
                    if all(evaluate(e) for e in step["tests"]):
                        expected = link["target"]
                        break
            elif kind == "repeat":
                code, actual = values
                repeats.add(code)
                put(victim, 0x5D, code)
                expected = int(all(evaluate(e) for e in repeat))
            elif kind == "outcome":
                attack, item, right, delay, success, counter, actual = values
                outcomes.add((attack, item, right, delay))
                counter_hits["returned" if success else "incoming"] += counter
                if success:
                    hit = bella["children"][2]["moves"][1]["tick"]["frame"]["hit"]
                    receiver = tables["parasoul" if attack >= 210 else "peacock"]
                else:
                    child = {167: 22, 171: 33, 193: 29, 197: 30}.get(attack, 32)
                    hit = descriptor(tables, attack, child, 0)
                    receiver = bella
                # Contact time and vulnerability are supplied by the runner.
                # All these descriptors leave the initial amount unchanged.
                if any(e[4] in ([1, 0x54], [1, 0x46], [1, 0x5B]) for e in hit["scripts"][1]):
                    raise RuntimeError("Unhandled damage modifier in the reflection fixture")
                cpu.mem_write(victim, bytes(0x2D0))
                for slot, value in ((0x40, 15500), (0x15, 0), (0x1B, 1),
                                    (0x46, counter), (0x54, hit["damage"])):
                    put(victim, slot, value)
                entry = next(m for m in receiver["moves"] if m["name"] == "s.Hit")
                record = next(f for f in entry["frames"] if f["flags"] & 1)
                for e in record["script"]:
                    evaluate(e)
                    if e[4] == [1, 0x40]:
                        break
                expected, _ = settle_life(cpu, victim, stack)
            else:
                raise ValueError("Unexpected deflector sample")
            if actual != expected:
                failures.append(dict(case=line, original=expected))
        if len(deflections) != 192 or repeats != set(range(32)) or len(outcomes) != 416:
            raise RuntimeError("Incomplete deflector conditions")
    ringlets = set()
    if args.ringlet_trace:
        child = load("filia")["children"][0]
        frame = child["moves"][0]["frames"][6]
        # The child reads its owner's flag 65 when it arms. The selected
        # incoming script reads the victim's OTG category, then writes
        # flags back to the child through the last-contact pointer.
        definition, index, move, categories, sentinel = (0x2004000, 0x2005000, 0x2006000, 0x2007000, 0x2008000)
        cpu.mem_write(0xC60314, struct.pack("<I", sentinel))
        cpu.mem_write(sentinel, struct.pack("<IIIxB", sentinel, sentinel, sentinel, 1))
        cpu.mem_write(victim + 0x2D0, bytes([1]))
        cpu.mem_write(victim + 0x2D4, struct.pack("<I", owner_point))
        cpu.mem_write(victim + 0x330, struct.pack("<I", definition))
        cpu.mem_write(definition + 0x2EC, struct.pack("<I", index))
        cpu.mem_write(index, struct.pack("<II", index + 4, move))
        cpu.mem_write(categories, struct.pack("<I", 0x0B87E379))
        for line in args.ringlet_trace.read_text(encoding="utf-8-sig").splitlines():
            name, right, used, mode, scale, stop, spin, after, code, owner = line.split()
            right, used, mode, scale = int(right), int(used), int(mode), float(scale)
            ringlets.add((name, right, used, mode, scale))
            cpu.mem_write(victim, bytes(0x2D0))
            cpu.mem_write(source, bytes(0x2D0))
            cpu.mem_write(owner_point + 0x2CC, struct.pack("<I", used * 2))
            matches = [v for v in frame["variants"] if all(evaluate(e)
                       for step in v["condition"]["steps"] for e in step["tests"])]
            if len(matches) != 1:
                raise RuntimeError("Unexpected Ringlet descriptor selection")
            put(victim, 0x53, scale)
            put(victim, 7, mode == 1)
            cpu.mem_write(move + 0x20, struct.pack("<II", categories, categories + 4 * (mode == 3)))
            for e in matches[0]["hit"]["scripts"][int(mode != 2)]:
                evaluate(e)
            flags = int.from_bytes(cpu.mem_read(source + 0x2C4, 4), "little")
            expected = [int(get(0x34)), 2 if flags & 2 else int(bool(flags & 4)),
                        get(0x53), int(get(0x5D)), used | (flags & 1)]
            if [int(stop), int(spin), float(after), int(code), int(owner)] != expected:
                failures.append(dict(case=line, original=expected))
        if len(ringlets) != 576 or len({key[0] for key in ringlets}) != 18:
            raise RuntimeError("Incomplete Ringlet samples")
    parries = set()
    if args.parry_trace:
        band = load("bigband")["moves"]
        children = {167: 22, 171: 33, 189: 28, 193: 29, 197: 30, 201: 49, 210: 32, 211: 32, 212: 32}
        # The large Argus beam is the only source in this sample with the
        # zero-stop category. The original looks it up through 00491b40.
        beam = tables["peacock"]["children"][49]["moves"][0]
        definition, index, move, categories, sentinel = (0x2004000, 0x2005000, 0x2006000, 0x2007000, 0x2008000)
        cpu.mem_write(0xC60314, struct.pack("<I", sentinel))
        cpu.mem_write(sentinel, struct.pack("<IIIxB", sentinel, sentinel, sentinel, 1))
        cpu.mem_write(source + 0x2D0, bytes([1]))
        cpu.mem_write(source + 0x330, struct.pack("<I", definition))
        cpu.mem_write(definition + 0x2EC, struct.pack("<I", index))
        cpu.mem_write(index, struct.pack("<II", index + 4, move))
        cpu.mem_write(victim + 0x2D4, bytes(4))
        for line in args.parry_trace.read_text(encoding="utf-8-sig").splitlines():
            label, attack, right, mode, tick, target, *fields = line.split()
            attack, right, mode, tick, target = map(int, (attack, right, mode, tick, target))
            if label != "parry" or len(fields) != 17:
                raise ValueError("Unexpected parry trace")
            key = (attack, right, mode, tick if attack == 201 else 0)
            if key in parries:
                raise ValueError("Duplicate parry trace")
            parries.add(key)
            chip, strength, gain, life, red, sm, dm, facing, gap, *actual = map(float, fields)
            if attack == 201:
                frame = beam["tick"]["frame"]
                hit = next(v["hit"] for v in [frame] + frame["variants"] if v.get("hit") and
                           v["hit"]["damage"] == (750 if tick == 5 else 300))
            elif attack in children:
                hit = descriptor(tables, attack, children[attack], 0)
            else:
                frames = tables["parasoul"]["moves"][attack]["frames"]
                hit = next(f["hit"] for f in frames if f.get("hit"))
            stance = 236 if mode >= 3 else 232 if attack == 127 else 228
            incoming = [hit["chip"], (0, 15, 20, 30)[hit["strength"]], hit["meter"]]
            if target != stance or facing != (1 - 2 * right) or struct.pack("<3f", chip, strength, gain) != struct.pack("<3f", *incoming):
                failures.append(dict(case=line, stance=stance, incoming=incoming))
                continue
            cpu.mem_write(victim, bytes(0x2D0))
            cpu.mem_write(source, bytes(0x2D0))
            tags = beam["categories"] if attack == 201 else []
            if tags:
                cpu.mem_write(categories, struct.pack("<" + "I" * len(tags), *tags))
            cpu.mem_write(move + 0x20, struct.pack("<II", categories, categories + 4 * len(tags)))
            put(source, 0x90, attack in children)
            put(owner_point, 0x42, sm)
            for slot, value in ((5, target != 236), (6, 1), (0x14, gap), (0x17, facing), (0x38, facing),
                                (0x1B, 1), (0x40, life), (0x41, red), (0x42, dm), (0x56, chip),
                                (0x58, strength), (0x59, gain), (0xA0, 1725)):
                put(victim, slot, value)
            for record in band[target]["frames"]:
                for e in record["script"]:
                    evaluate(e)
                for variant in record["variants"]:
                    if all(evaluate(e) for step in variant["condition"]["steps"] for e in step["tests"]):
                        for e in variant["script"]:
                            evaluate(e)
            # 004984b0 converts the signed script offset into a world position.
            put(victim, 0x2F4 // 4, 1725)
            put(victim, 0x328 // 4, 1725)
            cpu.mem_write(stack, struct.pack("<I", done))
            cpu.reg_write(UC_X86_REG_ESP, stack)
            cpu.reg_write(UC_X86_REG_ECX, victim)
            cpu.emu_start(0x4984B0, done, count=160)
            if cpu.reg_read(UC_X86_REG_EIP) != done:
                raise RuntimeError("The original parry position update did not return")
            dx = get(0x328 // 4) - 1725
            hp, recovery = settle_life(cpu, victim, stack)
            # The final PreHitstop script writes the defender's pause. A
            # separate clock for the attacking body was set on contact.
            for e in band[target + 1]["frames"][4]["script"]:
                evaluate(e)
            if attack == 201 and mode == 2:
                hp, recovery = life, red  # Infinite life Training setting
            expected = [hp, recovery, min(500, get(0x42, owner_point)), min(500, get(0x42)),
                        get(0x34, source), get(0x34), dx, get(0x9E)]
            if struct.pack("<8f", *actual) != struct.pack("<8f", *expected):
                failures.append(dict(case=line, original=expected))
        required = {(a, r, m, t) for a in (112, 117, 122, 127, *children) for r in range(2)
                    for m in range(5 if a in (167, 171, 210, 212) else 3)
                    for t in range(6 if a == 201 else 1)}
        if parries != required:
            raise RuntimeError("Incomplete parry samples")
    guard_trials, air_trials = set(), set()
    if args.air_guard_trace or args.air_shots_trace or args.strings_trace or args.lenny_trace:
        evaluate_guard, clock = make_guard(cpu, victim, 0x2004000, stack, done)
    if args.air_guard_trace:
        for line in args.air_guard_trace.read_text(encoding="utf-8-sig").splitlines():
            name, *fields = line.split()
            side, right, facing, height, control, actual = map(int, fields)
            if name not in guard_records:
                guard_records[name] = jump_guards(load(name)["moves"])
            key = (name, side, right, facing, height, control)
            if key in guard_trials:
                raise ValueError("Duplicate air guard input")
            guard_trials.add(key)
            for pose, tick in guard_records[name].items():
                expected = evaluate_guard(tick, facing * 2 - 1, right * 2 - 1, height, control, evaluate)
                if actual != expected:
                    failures.append(dict(air_guard=line, pose=pose, original=expected))
        required = {(name, side, right, facing, height, control)
                    for name in guard_records for side in (0, 1) for right in (0, 1) for facing in (0, 1)
                    for height in (1, 2, 3) for control in range(9 if side else 12)}
        if len(guard_records) != 18 or guard_trials != required:
            raise RuntimeError("Incomplete air guard inputs")
    if args.air_shots_trace:
        for line in args.air_shots_trace.read_text(encoding="utf-8-sig").splitlines():
            fields = line.split()
            move, child, hold, right, mode = map(int, fields[:5])
            facing, saved, velocity, hits, blocks, look, dx, dy, stop, stun, cost, sm, dm = map(float, fields[5:])
            key = (move, hold, right, velocity, mode)
            if key in air_trials:
                raise ValueError("Duplicate airborne projectile case")
            air_trials.add(key)
            moves = tables["peacock" if child == 32 else "parasoul"]["moves"]
            jump = jump_guards(moves)["JumpFall"]
            hit = descriptor(tables, move, child, hold)
            owner = 1 if right else -1
            control = (8, 9, 0 if right else 4, 4 if right else 0)[mode]
            block = evaluate_guard(jump, -owner, -owner, hit["height"], control, evaluate)
            raw = reaction(moves, hit, bool(block), owner, facing, saved, [100.25, 99.5], "j", 1, velocity)
            actual = [look, dx, stop, stun, cost, sm, dm, dy]
            if (hits, blocks) != (1 - block, block) or struct.pack("<8f", *raw) != struct.pack("<8f", *actual):
                failures.append(dict(air_projectile=line, original=raw, blocked=block))
        required = {(m, hold, right, velocity, mode)
                    for m in (167, 171, 189, 193, 197, 210, 211, 212)
                    for hold in ((0, 120, 239) if m == 171 else (0,)) for right in (0, 1)
                    for velocity in (-7, 7) for mode in range(4)}
        if air_trials != required:
            raise RuntimeError("Incomplete airborne projectile contacts")
    strings = set()
    if args.strings_trace:
        for line in args.strings_trace.read_text(encoding="utf-8-sig").splitlines():
            name, *fields = line.split()
            right, prior, first_child, stop, delay, freeze, window, actual = map(int, fields)
            key = (name, right, prior, first_child, stop, delay)
            if key in strings:
                raise ValueError("Duplicate blockstun timing")
            strings.add(key)
            if name not in block_records:
                block_records[name] = block_guards(load(name)["moves"])
            moves = block_records[name]
            entry = moves["c.BlockStunStart" if prior == 2 else "s.BlockStunStart"]
            current = moves[("s.BlockStun_High", "c.BlockStun_Low", "s.BlockStun_Mid")[prior - 1]]
            measured = clock(entry, prior, stop, first_child, delay, evaluate)
            expected, index = 0, 0
            for control in (8, 2, 4 if right else 0):
                for height in (1, 2, 3):
                    for helper in (0, 1):
                        facing = 1 - 2 * right
                        value = evaluate_guard(current["tick"], facing, facing, height, control, evaluate,
                                      (current, prior, *measured, helper))
                        expected |= value << index
                        index += 1
            if (freeze, window) != measured or actual != expected:
                failures.append(dict(blockstun=line, original=expected, timers=measured))
        required = {(name, r, p, c, f, t) for name in block_records for r in (0, 1) for p in (1, 2, 3)
                    for c in (0, 1) for f in (6, 14) for t in (0, 5, 6, 9, 10, 13, 14)}
        if strings != required or len(block_records) != 18:
            raise RuntimeError("Incomplete follow-up guard samples")
    pushes = {}
    push_frames_checked = 0
    if args.pushblock_trace:
        for line in args.pushblock_trace.read_text(encoding="utf-8-sig").splitlines():
            name, *values = line.split()
            side, stance, freeze, tick, *actual = map(int, values)
            samples = pushes.setdefault((name, side, stance, freeze), [])
            if tick != len(samples):
                raise ValueError("Out of order or repeated pushblock frame")
            samples.append(tuple(actual))
        for (name, side, stance, freeze), samples in pushes.items():
            if name not in push_tables:
                push_tables[name] = push_records(load(name)["moves"])
            expected = list(push_frames(cpu, victim, owner_point, stack, push_tables[name],
                                        side, stance, freeze, put, get, evaluate))
            if len(samples) != len(expected):
                raise ValueError("Incomplete pushblock trace")
            for frame, (actual, original) in enumerate(zip(samples, expected)):
                push_frames_checked += 1
                if actual != original:
                    failures.append(dict(pushblock=[name, side, stance, freeze, frame],
                                         actual=actual, original=original))
        required = {(name, side, stance, freeze) for name in push_tables
                    for side in (0, 1) for stance in (0, 1, 2) for freeze in (0, 6)}
        if len(push_tables) != 18 or set(pushes) != required:
            raise RuntimeError("Missing pushblock cases")
    recoil_cases = {}
    recoil_steps = 0
    if args.recoil_trace:
        for line in args.recoil_trace.read_text(encoding="utf-8-sig").splitlines():
            name, move, right, guard, gap, tick, *numbers = line.split()
            key = (name, int(move), int(right), int(guard), int(gap))
            samples = recoil_cases.setdefault(key, [])
            if len(samples) != int(tick):
                raise RuntimeError("Reordered or duplicate corner recoil sample")
            samples.append(tuple(map(float, numbers)))
        filia = load("filia")["moves"]
        hits = {i: next(f["hit"] for f in filia[i]["frames"] if f.get("hit")) for i in (97, 100)}
        for key, samples in recoil_cases.items():
            name, move, right, guard, gap = key
            if name not in recoil_tables:
                recoil_tables[name] = recoil_table(load(name))
            expected = list(recoil_frames(cpu, victim, owner_point, 0x200C000, stack, done, recoil_tables[name],
                                          hits[move], right, guard, gap, put, get, reaction))
            if len(samples) != len(expected):
                raise RuntimeError("Missing corner recoil samples")
            for tick, (actual, original) in enumerate(zip(samples, expected)):
                recoil_steps += 1
                if struct.pack("<8f", *actual) != struct.pack("<8f", *original):
                    failures.append(dict(recoil=key, tick=tick, actual=actual, original=original))
        required = {(name, move, right, guard, gap) for name in recoil_tables for move in (97, 100)
                    for right in (0, 1) for guard in (0, 1) for gap in (0, 2, 3, 18, 95)}
        if len(recoil_tables) != 18 or set(recoil_cases) != required:
            raise RuntimeError("Incomplete corner recoil coverage")
    lenny = set()
    if args.lenny_trace:
        table = tables["peacock"]
        frames = table["children"][52]["moves"][5]["frames"]
        explosion = next(v["hit"] for f in frames for v in [f] + f["variants"] if v.get("hit"))
        records = push_records(table["moves"])
        poses = {m["name"]: m["tick"] for m in table["moves"] if m["name"] in ("Stand", "JumpFall")}
        for line in args.lenny_trace.read_text(encoding="utf-8-sig").splitlines():
            fields = line.split()
            key = tuple(map(int, fields[:7]))
            side, right, facing, from_right, air, control, protection = key
            if key in lenny:
                raise ValueError("Duplicate self-hit sample")
            lenny.add(key)
            actual = list(map(float, fields[7:]))
            if protection == 3:
                expected = [0, 0, 0, 0, 0, 0, 0, 10000, 10000, 10, 80, 0, 0]
            else:
                # Slot 17 follows the opposing point even if the explosion
                # comes from behind Peacock. Slot 81:38 follows Lenny.
                toward = 2 * right - 1
                direction = (8, 4 if right else 0, 0 if right else 4)[control]
                blocked = evaluate_guard(poses["JumpFall" if air else "Stand"], toward, toward,
                                         explosion["height"], direction, evaluate)
                look, dx, stop, stun, _, sm, dm, dy = reaction(
                    table["moves"], explosion, blocked, -toward, 2 * facing - 1, 0, [10, 80],
                    "j" if air else "s", 1, 0, self_side=side)
                life, recoverable = settle_life(cpu, victim, stack)
                shove = 0
                if blocked:
                    # 0049ff80 retains the launcher at +37c for this hit.
                    shove = next(push_frames(cpu, victim, victim, stack, records,
                                             right, 2 if air else 0, 0, put, get, evaluate))[3]
                expected = [1, blocked, look, dx, dy, stop, stun, life, recoverable, sm, dm, shove, 0]
            if actual != expected:
                failures.append(dict(lenny=key, original=expected, actual=actual))
        if len(lenny) != 288:
            raise RuntimeError("Incomplete Lenny reactions")
    report = dict(sha256=VERIFIED, cases=len(seen), counts=counts, ringlet_cases=len(ringlets),
                  lenny_reactions=len(lenny),
                  recoil_runs=len(recoil_cases), recoil_frames=recoil_steps,
                  pushblock_runs=len(pushes), pushblock_frames=push_frames_checked,
                  blockstun_states=len(strings), followup_checks=len(strings) * 18,
                  air_guard_inputs=len(guard_trials), air_guard_checks=len(guard_trials) * 3,
                  air_projectiles=len(air_trials),
                  parry_contacts=len(parries),
                  deflector_links=len(deflections), repeat_conditions=len(repeats),
                  reflected_trials=len(outcomes), counter_hits=counter_hits,
                  meter_cases=len(meter_cases), defenders=len(defenders), mismatches=len(failures),
                  examples=failures[:8])
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
