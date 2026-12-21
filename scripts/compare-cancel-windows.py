"""Compare jab cancel inputs with the installed x86 command matcher and transition selector."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

from original_charges import compare_charges
from original_sequels import compare_sequels
from original_landings import compare_landings
from original_followups import compare_followups
from original_rotations import compare_rotations
from original_priority import compare_priority


VERIFIED = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("exe", "runner", "data", "dump", "module-dir", "report", "chains-trace", "charges-trace", "sequels-trace", "landings-trace", "followups-trace",
                   "rotations-trace", "priority-trace", "air-priority-trace"):
        parser.add_argument("--" + option, type=Path, required=option in ("exe", "runner", "data"))
    args = parser.parse_args()
    if args.module_dir:
        sys.path.insert(0, str(args.module_dir.resolve()))
    import pefile
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_32
    from unicorn.x86_const import (UC_X86_REG_EAX, UC_X86_REG_EBP, UC_X86_REG_ECX,
                                   UC_X86_REG_EDI, UC_X86_REG_EIP, UC_X86_REG_ESI,
                                   UC_X86_REG_ESP, UC_X86_REG_MXCSR)

    image = args.exe.read_bytes()
    if hashlib.sha256(image).hexdigest() != VERIFIED:
        parser.error("The executable differs from the verified comparison build")
    pe = pefile.PE(data=image)
    cpu = Uc(UC_ARCH_X86, UC_MODE_32)
    base = pe.OPTIONAL_HEADER.ImageBase
    cpu.mem_map(base, (pe.OPTIONAL_HEADER.SizeOfImage + 4095) & ~4095)
    cpu.mem_write(base, pe.get_memory_mapped_image())
    entity, node, steps, tests = 0x2000000, 0x2001000, 0x2002000, 0x2003000
    history, items, result = 0x2004000, 0x2005000, 0x2009000
    stack, stop = 0x2010000, 0x2018000
    cpu.mem_map(entity, 0x20000)
    cpu.reg_write(UC_X86_REG_MXCSR, 0x1F80)
    cpu.mem_write(history, struct.pack("<4I", items, items + 64 * 28, items + 64 * 28, 63))

    def install(condition):
        # The standing chain is a single step with a linked list of
        # comparisons. Refuse unhandled state instead of comparing zeros.
        if len(condition["steps"]) != 1 or condition["reject"] or condition["window"] != 1:
            raise ValueError("Expected a single standing punch command")
        step = condition["steps"][0]
        cpu.mem_write(node, struct.pack("<HH6I", 1, condition["buffer"], condition["flags"],
                                        steps, steps + 28, steps + 28, 0, 0))
        cpu.mem_write(steps, struct.pack("<18BHB3xI", *step["directions"], *step["buttons"],
                                         step["hold"], step["invert"], tests if step["tests"] else 0))
        for i, (opcode, comparison, left, other, right) in enumerate(step["tests"]):
            if not comparison or left[0] != 1 or left[1] not in (3, 0x7F, 0x3E, 0x8B) or right[0] != 0:
                raise ValueError("Unexpected condition in the normal link")
            following = tests + (i + 1) * 36 if i + 1 < len(step["tests"]) else 0
            cpu.mem_write(tests + i * 36, struct.pack("<9I", *left, *other, *right, 1, following, opcode))

    def write_history(tick, commands):
        # Tap LP at startup. Button slots 7 and 6 also record the
        # aggregate punch and kick edges. A low command taps down.
        samples = bytearray([8, 10, 10] + [4] * 15 + [0] * 10) * 64
        for edge, button, low in [(0, 0, False), *commands]:
            if edge > tick:
                continue
            for age, value in ((tick - edge, 0), (tick - edge - 1, 1)):
                if 0 <= age < 64:
                    start = (63 - age) * 28 + 3
                    if low and not value:
                        samples[start - 3] = 2
                    samples[start + button] = samples[start + (7 if button < 3 else 6)] = value
        cpu.mem_write(items, bytes(samples))

    def original(press, contact, facing, key=1, low=False):
        # Contact comes from the control trial. The script sees its total
        # on the next check. Use a grounded light attack with no input delay.
        tick = max(press, contact + 1)
        cpu.mem_write(entity + 3 * 4, struct.pack("<f", float(contact >= 0)))
        cpu.mem_write(entity + 0x7F * 4, struct.pack("<f", 1))
        cpu.mem_write(entity + 0x3E * 4, struct.pack("<f", 2))
        write_history(tick, [(press, key, low)])
        cpu.mem_write(result, bytes([255] * 8))
        cpu.mem_write(stack, struct.pack("<7I", stop, history, 0, facing, entity, result, result + 4))
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.reg_write(UC_X86_REG_ECX, node)
        cpu.emu_start(0x46DC00, stop, count=10000)
        if cpu.reg_read(UC_X86_REG_EIP) != stop:
            raise RuntimeError("The original input matcher did not return")
        matched = bool(cpu.reg_read(UC_X86_REG_EAX) & 255)
        if matched and struct.unpack("<i", cpu.mem_read(result, 4))[0] != tick - press:
            raise RuntimeError("The input matcher consumed the wrong history entry")
        return matched

    data = str(args.data.resolve())
    runner = args.runner.resolve()
    dump = args.dump or runner.with_name("skullgirls-foit-dump" + runner.suffix)
    # Peacock checks Stand's links on the tick a missed jab expires.
    # A jab-only command selector cannot tell a fresh normal on that tick
    # from a cancelled jab. Measure the transition with the full actor.
    recovery = {}
    def whiff_exit(right, source, target, button, low, end, press):
        import importlib
        module = importlib.import_module("compare-roster")
        if not recovery:
            modules = args.module_dir or Path(__file__).resolve().parents[1] / "output/native-compare-deps"
            module.init_oracle(args.exe.resolve(), dump.resolve(), args.data.resolve(), modules.resolve(), True)

        def follow(tick, key):
            tag = (right, tick, key)
            if tag not in recovery:
                frames = [(0, 0)] * 5 + [(16, 0)] + [(0, 0)] * end
                if tick:
                    frames[5 + tick] = (key, 0)
                case = dict(character="peacock", opponent="filia", player=1, facing_right=right,
                            id=f"peacock.jab-end.{int(right)}.{tick}.{key}", gap=575,
                            meter=(500, 500), frames=frames)
                rows = list(module.oracle.run_case(case))
                if len(rows) != len(frames) or rows[5]["move"] != source:
                    raise RuntimeError("Original missed jab control did not start")
                if any(row["hits"] or row["blocked"] for row in rows):
                    raise RuntimeError("Original missed jab control made contact")
                recovery[tag] = next((i, row["move"]) for i, row in enumerate(rows[6:], 1)
                                     if row["move"] != source)
            return recovery[tag]

        last, idle = follow(0, 0)
        if last != end or idle == target:
            raise RuntimeError("Original and host jab recovery times disagree")
        return follow(press, (16 << button) | (4 if low else 0)) == (last, target)

    output = subprocess.run([str(runner), data, "--cancels"], text=True, capture_output=True,
                            check=True, timeout=300).stdout
    loaded = None
    counts = Counter()
    trials = set()
    jabs, air_jabs = {}, {}
    failures = []
    mismatches = 0
    for line in output.splitlines():
        name, direction, outcome, *fields = line.split()
        trial = (name, direction, outcome)
        if trial in trials:
            raise ValueError("Duplicate cancel trial")
        trials.add(trial)
        values = dict(field.split("=", 1) for field in fields)
        source, target = int(values["source"]), int(values["target"])
        if loaded != (name, source, target):
            table = json.loads(subprocess.check_output([str(dump), data, name], timeout=60))
            link, = [item for item in table["moves"][source]["transitions"] if item["target"] == target]
            install(link["condition"])
            jabs[name] = (source, target, table["moves"][source])
            if args.air_priority_trace:
                moves = table["moves"]
                origin, = [i for i, m in enumerate(moves) if m["name"] in ("j.WP", "j.Jab", "j.LP")]
                medium, = [i for i, m in enumerate(moves) if m["name"] in ("j.MP", "j.Strong")]
                air_jabs[name] = (origin, medium, moves[origin])
            loaded = (name, source, target)
        for press, flag in enumerate(values["accepted"], 1):
            expected = original(press, int(values["contact"]), direction == "right")
            if name == "peacock" and outcome == "whiff":
                expected = whiff_exit(direction == "right", source, target, 1, False,
                                      len(values["accepted"]), press)
            counts[outcome] += 1
            counts["accepted"] += int(expected)
            if expected != (flag == "1"):
                mismatches += 1
                if len(failures) < 10:
                    failures.append(dict(trial=trial, tick=press, original=expected, runtime=flag == "1"))
    names = {trial[0] for trial in trials}
    if len(names) != 18 or trials != {(n, d, o) for n in names for d in ("left", "right")
                                     for o in ("hit", "block", "whiff")}:
        raise RuntimeError("Incomplete roster or cancel trials")

    def install_normals(moves, jab, target_codes):
        nonlocal node, steps, tests
        # Keep the original link order. This fixture has no motions,
        # assists, super inputs, releases or simultaneous chords.
        current = [link for link in moves[jab]["transitions"] if link["target"] in target_codes]
        if len(current) != 8:
            raise ValueError("Expected eight direct punch and kick links")
        cpu.mem_write(move + 2, struct.pack("<HII", len(current), 0, links))
        for index, link in enumerate(current):
            node, steps, tests = (entity + addr + index * 0x100 for addr in (0x1000, 0x2000, 0x3000))
            install(link["condition"])
            cpu.mem_write(links + index * 4, struct.pack("<I", node))
        return [target_codes[link["target"]] for link in current]

    def scan(start, end):
        cpu.reg_write(UC_X86_REG_ESP, stack - 0x800)
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_EDI, entity)
        cpu.emu_start(start, end, count=50000)
        if cpu.reg_read(UC_X86_REG_EIP) != end:
            raise RuntimeError("Command scan did not finish")

    def competing(commands, contact, freeze, facing):
        # FUN_004985c0 records potential transitions on each frozen
        # tick. The exit pass rechecks their state tests in table order.
        cpu.mem_write(entity + 0xE0, struct.pack("<f", 1 if facing else -1))
        cpu.mem_write(entity + 3 * 4, struct.pack("<f", 1))
        cpu.mem_write(entity + 0x366, bytes(1))
        cpu.mem_write(flags, bytes(4))
        for tick in range(contact + 1, contact + freeze + 1):
            write_history(tick, commands)
            scan(0x49876D, 0x498AB1)
        scan(0x499EF5, 0x499FA1)
        return cpu.reg_read(UC_X86_REG_ESI)

    def command(tick, code):
        return tick, (1, 2, 4, 5)[code // 2], code % 2

    singles, pairs, controls = set(), set(), {}
    single_checks = later_wins = 0
    if args.chains_trace:
        move, links, flags = entity + 0x600, entity + 0x800, entity + 0x900
        cpu.mem_write(entity + 0x2EC, struct.pack("<I", move))
        cpu.mem_write(entity + 0x394, struct.pack("<I", flags))
        cpu.mem_write(entity + 0x3B4, bytes(cpu.mem_read(history, 16)))
        cpu.mem_write(entity + 0x6C, struct.pack("<f", 1))
        # Ms. Fortune starts with her head attached in these tests.
        cpu.mem_write(entity + 0x8B * 4, struct.pack("<f", 0))
        loaded = order_trial = None
        for line in args.chains_trace.read_text(encoding="utf-8-sig").splitlines():
            kind, name, facing, mode, src, contact, freeze, *fields = line.split()
            facing, mode, src, contact, freeze = map(int, (facing, mode, src, contact, freeze))
            trial = (name, facing, mode)
            if controls.setdefault(trial, (src, contact, freeze)) != (src, contact, freeze):
                raise ValueError("Inconsistent control trial for buffered inputs")
            if loaded != name:
                moves = json.loads(subprocess.check_output([str(dump), data, name], timeout=60))["moves"]
                labels = ("Strong", "Fierce", "Fwd", "RH") if name in ("filia", "fukua") else ("MP", "HP", "MK", "HK")
                targets = {m["index"]: 2 * i + low for m in moves for i, label in enumerate(labels)
                           for low, prefix in enumerate(("s.", "c.")) if m["name"] == prefix + label}
                if len(targets) != 8:
                    raise ValueError("Incomplete set of normal targets")
                loaded = name
            if kind == "single":
                order_trial = None
                end, code, target = map(int, fields[:3])
                key = (*trial, code)
                if key in singles or targets.get(target) != code:
                    raise ValueError("Duplicate or incorrect single command")
                singles.add(key)
                link, = [l for l in moves[src]["transitions"] if l["target"] == target]
                install(link["condition"])
                offsets = sorted(t for t in {1, contact - 5, contact - 4, contact, contact + 1,
                                             contact + freeze - 1, contact + freeze + 1, end - 1} if 0 < t < end)
                if name == "peacock" and mode == 2:
                    offsets = sorted(set(offsets) | {end - 2})
                if len(offsets) != len(fields[3]):
                    raise ValueError("Missing normal timings")
                for t, flag in zip(offsets, fields[3]):
                    expected = original(t, contact, facing, *command(t, code)[1:])
                    if name == "peacock" and mode == 2:
                        expected = whiff_exit(bool(facing), src, target, *command(t, code)[1:], end - 1, t)
                    single_checks += 1
                    if expected != (flag == "1"):
                        mismatches += 1
                        if len(failures) < 10:
                            failures.append(dict(single=key, tick=t, original=expected, runtime=flag))
            elif kind == "pair":
                first, second, actual = map(int, fields)
                key = (*trial, first, second)
                if key in pairs or contact < 0 or freeze < 3:
                    raise ValueError("Duplicate or invalid competing commands")
                pairs.add(key)
                if order_trial != trial:
                    order = install_normals(moves, src, targets)
                    order_trial = trial
                commands = [command(contact + 1, first), command(contact + freeze, second)]
                selected = competing(commands, contact, freeze, facing)
                expected = order[selected] if selected < len(order) else -1
                later_wins += expected == second
                if actual != expected:
                    mismatches += 1
                    if len(failures) < 10:
                        failures.append(dict(pair=key, original=expected, runtime=actual))
            else:
                raise ValueError("Unknown input trial")
        required = {(n, f, m, i) for n in names for f in (0, 1) for m in range(3) for i in range(8)}
        if singles != required or pairs != {(*key, j) for key in required if key[2] < 2 for j in range(8) if j != key[-1]}:
            raise RuntimeError("Incomplete normal cancel trials")
    def load_fighter(name):
        return json.loads(subprocess.check_output([str(dump), data, name], timeout=60))

    def load_moves(name):
        return load_fighter(name)["moves"]

    charge_cases, charge_accepts = 0, {}
    if args.charges_trace:
        charge_cases, charge_accepts, errors = compare_charges(
            args.charges_trace, load_moves, cpu, entity, history, items, result, stack, stop, failures)
        mismatches += errors
    sequel_cases, sequel_accepts, leap_frames = 0, {}, 0
    if args.sequels_trace:
        sequel_cases, sequel_accepts, leap_frames, errors = compare_sequels(
            args.sequels_trace, load_fighter, cpu, entity, history, items, result, stack, stop, failures)
        mismatches += errors
    landing_cases, landing_accepts = 0, {}
    if args.landings_trace:
        landing_cases, landing_accepts, errors = compare_landings(
            args.landings_trace, load_fighter, cpu, entity, history, items, result, stack, stop, failures)
        mismatches += errors
    followups = {}
    if args.followups_trace:
        followups = compare_followups(args.followups_trace, load_fighter, cpu, entity, failures)
        mismatches += sum(outcome["errors"] for outcome in followups.values())
    rotations = {}
    if args.rotations_trace:
        rotations = compare_rotations(args.rotations_trace, load_fighter, cpu, entity, failures)
        mismatches += rotations["errors"]
    priority = {}
    if args.priority_trace:
        priority = compare_priority(args.priority_trace, jabs, cpu, entity, failures)
        mismatches += priority["errors"]
    air_priority = {}
    if args.air_priority_trace:
        air_priority = compare_priority(args.air_priority_trace, air_jabs, cpu, entity, failures, airborne=True)
        mismatches += air_priority["errors"]
    report = dict(sha256=VERIFIED, charge_cases=charge_cases, charge_accepts=charge_accepts,
                  priority=priority, air_priority=air_priority,
                  followups=followups, rotations=rotations,
                  landing_cases=landing_cases, landing_accepts=landing_accepts,
                  sequel_cases=sequel_cases, sequel_accepts=sequel_accepts, leap_frames=leap_frames,
                  trials=len(trials), cases=sum(counts[k] for k in ("hit", "block", "whiff")),
                  full_jab_replays=len(recovery), normal_inputs=single_checks, competing_inputs=len(pairs), later_wins=later_wins,
                  counts=counts, mismatches=mismatches, examples=failures)
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    return int(mismatches != 0)


if __name__ == "__main__":
    sys.exit(main())
