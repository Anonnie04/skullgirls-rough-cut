"""Check Valentine's AED commands, reserve selection, overlap and life writes."""

from itertools import product
import struct

from original_floor import AirRecords, OriginalFloor, bits


def reserve_numbers(native, side, first_dead, second_dead):
    from unicorn.x86_const import (UC_X86_REG_EBP, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EDI,
                                   UC_X86_REG_ESI, UC_X86_REG_XMM0, UC_X86_REG_XMM3, UC_X86_REG_XMM6)
    # 0058a190 has counted the dead teammates. Run the stores to slot
    # 1A with both reserve pointers and the real side offset.
    cpu, base = native.cpu, native.entity
    manager, point = base + 0x2000, base + 0x3000
    start = 3 * side
    native.put(manager + start * 4 + 0x1A0, "II", start + 1, start + 2)
    native.put(manager + start * 4 + 0x1D4, "III", point, point + 0x400, point + 0x800)
    native.put(native.stack - 0x160, "B", first_dead)
    for reg, value in ((UC_X86_REG_EBP, native.stack), (UC_X86_REG_ECX, second_dead),
                       (UC_X86_REG_EDX, point), (UC_X86_REG_EDI, manager), (UC_X86_REG_ESI, start),
                       (UC_X86_REG_XMM0, bits(1)), (UC_X86_REG_XMM3, bits(1.5)), (UC_X86_REG_XMM6, bits(-1))):
        cpu.reg_write(reg, value)
    native.run(0x58D43C, 0x58D4AD)
    return [struct.unpack("<f", cpu.mem_read(point + n * 0x400 + 0x68, 4))[0] for n in (1, 2)]


def aed_records(native, fighter, right, chord):
    actor = AirRecords(native, fighter, right, 0, 1875, 0, 0, 0)
    actor.set(0x85, 1)
    actor.set(5, 1)
    actor.set(0x42, 500)
    actor.set(0x1B, 1)
    history = bytearray(actor.neutral * 64)
    for i, d in enumerate((2, 3, 4), 61):
        history[i * 28] = d if right else 4 - d
    for i in range(6):
        if chord & (1 << i):
            history[63 * 28 + 3 + i] = 0
    history[63 * 28 + 9:63 * 28 + 11] = bytes(2)
    native.cpu.mem_write(actor.inputs, bytes(history))
    choices = [link for link in fighter["moves"][21]["transitions"] if link["target"] in (248, 249)]
    command = next(link["target"] for link in choices if actor.matches(link["condition"]))
    actor.enter(command)
    tick = 0
    paid = None
    tries = []
    for _ in range(300):
        record = actor.clock()
        if record >= len(actor.move["frames"]):
            if actor.current == 250:
                if len(tries) != 2 or paid is None:
                    raise ValueError("Missing AED attempt or debit")
                return paid, tries, tick
            actor.enter(actor.move["successor"])
            continue
        frame = actor.move["frames"][record]
        if actor.current == 250:
            for variant in frame["variants"]:
                hit = variant.get("hit")
                if hit and hit["height"] == 16 and actor.matches(variant["condition"]):
                    tries.append((tick, hit))
        actor.run_record(record)
        if paid is None and actor.slot(0xAA) == 500:
            paid = tick
        if frame["sprites"][1] and tries and tick == tries[-1][0]:
            if actor.slot(0x8F) != 5:
                raise ValueError("Expected a same-team contact window")
        tick += int(not actor.slot(0x3A))
    raise ValueError("Unfinished AED")


def patient(native, fighter, side, right, number, hit):
    body = AirRecords(native, fighter, right, 0, 0, 0, 0, 0)
    body.set(0x19, side + 1)
    body.set(0x1A, number)
    body.set(0x1B, 0)
    body.set(0x40, 0)
    body.set(0x41, 0)
    step = dict(directions=[9, 10, 10], buttons=[10] * 15, hold=0, invert=False, tests=hit["scripts"][2])
    if not body.matches(dict(window=1, buffer=0, flags=4, steps=[step], reject=None)):
        return None
    body.apply(hit["scripts"][0])
    if body.slot(0x41) != body.slot(0x40):
        raise ValueError("Revived life and recoverable life differ")
    return int(body.slot(0x40)), int(body.slot(0x34))


def compare_revivals(native, path, names, load, transform, overlap, failures):
    def read_boxes(fields):
        x, facing, pose, count = (int(float(next(fields))) for _ in range(4))
        if not count or pose <= 1:
            raise ValueError("Missing active AED pose")
        boxes = [transform([int(next(fields)) for _ in range(4)], x, 64, facing, 1, 1) for _ in range(count)]
        return pose, facing, boxes

    names = tuple(names)
    roster = {}
    choices = {}
    valentine = load("valentine")
    for right, chord in product(range(2), (18, 36)):
        choices[right, chord] = aed_records(native, valentine, right, chord)
    seen = set()
    revived = fallback = pairs = 0
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        tag, fighter, *fields = line.split()
        if tag != "A" or fighter not in names:
            raise ValueError(f"Unexpected AED trial {fighter}")
        side, right, chord, layout, *observed = map(int, fields[:12])
        key = fighter, side, right, chord, layout
        if key in seen:
            raise ValueError(f"Duplicate AED trial {key}")
        seen.add(key)
        if fighter not in roster:
            roster[fighter] = load(fighter)
        patient_data = roster[fighter]
        parts = iter(fields[12:])
        attack_pose, _, attack = read_boxes(parts)
        targets = [read_boxes(parts), read_boxes(parts)]
        if next(parts, None) is not None:
            raise ValueError("Extra AED boxes")
        if attack_pose != valentine["moves"][250]["frames"][44]["sprites"][1]:
            raise ValueError("Incorrect AED pose")
        paid, attempts, done = choices[right, chord]
        ranks = reserve_numbers(native, side, True, True)
        life, restored, slot, stop = [0, 0], -1, -1, -1
        for tick, hit in attempts:
            for index, (pose, facing, hurt) in enumerate(targets):
                name = "OnFloor_Front_Dead_Assist" if index else "OnFloor_Back_Dead_Assist"
                dead = next(move for move in patient_data["moves"] if move["name"] == name)
                if pose != next(frame["sprites"][1] for frame in dead["frames"] if frame["sprites"][1] > 1):
                    raise ValueError(f"Unexpected fallen pose for {key}")
                result = patient(native, patient_data, side, facing, ranks[index], hit)
                if not result:
                    continue
                pairs += len(attack) * len(hurt)
                if sum(overlap(a, b) for a in attack for b in hurt):
                    life[index], stop = result
                    slot, restored = index, tick
                    revived += 1
                    fallback += tick != attempts[0][0]
                    break
            if slot >= 0:
                break
        expected = [paid, attempts[0][0], restored, slot, stop, done, *life]
        if observed != expected:
            failures.append(dict(revival=key, actual=observed, original=expected))
    if seen != set(product(names, range(2), range(2), (18, 36), range(4))):
        raise ValueError("Incomplete AED coverage")
    return dict(commands=len(seen), pairs=pairs, restored=revived, fallback=fallback)
