"""Compare live projectile pairs with the original x86 contact procedure.

The runner supplies the installed attack rectangles and descriptor fields for
each candidate tick. The assist passes assume overlapping rectangles and use
the observed vulnerability and scaling. The original contact and reaction
routines calculate the resulting reserve life. The Filia pass also supplies
the victim protection mask and compares hitstop. The fixtures omit optional
categories, captures, training overrides and spawn callbacks.
"""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
import sys

from original_life import settle_life
from original_wish_maker import compare_wishes
from original_crossing import compare_kicks


VERIFIED = "c18918f3592ea0bfbbee3405e0777a5dde04cbc190564762f1f88bedb3428509"


def tricobezoar_flights(exe, dump, data):
    """Replay child 3 from the paired fixture's stage center in both directions."""
    from filia_reference import FiliaReference, _Projectile, _Trial

    game = FiliaReference(exe, dump, data)
    game.native.set_floor(64)
    spawn, = (s for frame in game.fighter["moves"][191]["frames"] for s in frame["spawns"]
              if s["child"] == 3)
    samples = {}
    for right in (True, False):
        owner = _Trial(game.native, game.tables, game.fighter, right, 1375 if right else 2375, 1000)
        # At age 2 the startup impulse places the shot at (1875, 125).
        # paired_filia creates it there and steps once before sampling.
        shot = _Projectile(owner, dict(spawn, x=312, y=-37.5))
        for age in range(27):
            if not shot.tick():
                raise RuntimeError(f"Tricobezoar expired at age {age}")
            if age >= 3:
                boxes = game.tables.boxes[shot.pose - 1][0]
                samples[right, age - 3] = (int(shot.x), int(shot.y), int(right), shot.hit["damage"], boxes)
        if shot.tick():
            raise RuntimeError("Tricobezoar survived its original viewport exit")
    return samples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("exe", "runner", "data", "module-dir", "report"):
        parser.add_argument("--" + option, type=Path, required=option in ("exe", "runner", "data"))
    parser.add_argument("--assist-trace", type=Path)
    parser.add_argument("--attacker-trace", type=Path)
    parser.add_argument("--life-trace", type=Path)
    parser.add_argument("--strike-trace", type=Path)
    parser.add_argument("--filia-assist-trace", type=Path)
    parser.add_argument("--filia-clash-trace", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--interception-trace", type=Path)
    group.add_argument("--roster-interception-trace", type=Path,
                       help="Only the mirror and Filia helper probes, with no mixed projectile trials")
    parser.add_argument("--lenny-trace", type=Path)
    parser.add_argument("--bubble-trace", type=Path)
    parser.add_argument("--wish-trace", type=Path)
    parser.add_argument("--kick-trace", type=Path)
    parser.add_argument("--dump", type=Path)
    args = parser.parse_args()
    roster_only = args.roster_interception_trace is not None
    if roster_only:
        if any(value for key, value in vars(args).items()
               if key.endswith("_trace") and key != "roster_interception_trace"):
            parser.error("The roster interception check accepts only its own trace")
        args.interception_trace = args.roster_interception_trace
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
    cpu.mem_map(0, 0x1000)  # FS thread data
    cpu.mem_map(0x2000000, 0x30000)
    cpu.reg_write(UC_X86_REG_MXCSR, 0x1F80)
    a, b, output, stack = 0x2000000, 0x2004000, 0x2009000, 0x2020000

    def put(address, fmt, *values):
        cpu.mem_write(address, struct.pack("<" + fmt, *values))

    def read(address, fmt):
        return struct.unpack("<" + fmt, cpu.mem_read(address, struct.calcsize("<" + fmt)))

    # Empty category map, initialized mode objects and thread-local storage.
    sentinel = 0x2012000
    put(0xC60314, "I", sentinel)
    put(sentinel, "III", sentinel, sentinel, sentinel)
    put(sentinel + 13, "B", 1)
    put(0xC5D33C, "I", 0x2013000)
    put(0xC5EA4C, "I", 0x2014000)
    put(0x2C, "I", 0x2018000)
    put(0x2018000, "I", 0x2019000)

    def entity(at, side, row, conditional=False):
        x, y, facing = (int(next(row)) for _ in range(3))
        sx, sy, flags, projectile, protection = (float(next(row)) for _ in range(5))
        stun, damage, chip, stop, reaction, height, strength, bits, extra = (int(next(row)) for _ in range(9))
        gain = float(next(row))
        responses = [int(next(row)) for _ in range(4)]
        count = int(next(row))
        if not 0 <= count <= 32 or (bits & 4 and not conditional) or height & 4:
            raise ValueError("Unexpected descriptor in the ordinary projectile fixture")
        cpu.mem_write(at, bytes(0x2000))
        parent, hit, move, frame, sprite, rect = (at + offset for offset in
                                                 (0x1000, 0x500, 0x600, 0x700, 0x800, 0x900))
        for obj in (parent, at):
            put(obj + 0x2D4, "I", parent)
            put(obj + 0x2D8, "I", (b if at == a else a) + 0x1000)
            put(obj + 0x2E8, "I", obj)
            put(obj + 0x330, "I", obj)
            put(obj + 0x2EC, "I", move)
            put(obj + 0xBC, "I", 0x12121212 + side)
            put(obj + 0x64, "f", side)
            put(obj + 0x100, "f", 14300)
            put(obj + 0x110, "ff", 1, 1)
            put(obj + 0x14C, "f", 1)
            put(obj + 0xE0, "f", 1 if facing else -1)
        put(parent + 0x6C, "f", 1)
        put(at + 0x290, "ff", sx, sy)
        put(at + 0x23C, "ff", flags, projectile)
        put(at + 0xF4, "f", protection)
        put(at + 0x2FC, "ii", x, y)
        put(at + 0x280, "ff", x, y)
        put(at + 0x364, "B", 8)
        put(at + 0x378, "I", hit)
        # FUN_00484500. Disable the post-hit spawn in this fixture. Neither
        # the reaction choice nor the contact test requires that callback.
        put(hit + 8, "HhHHH8B", stun, -2, damage, chip, stop, reaction, height,
            *responses, strength, (bits >> 5) | ((extra & 31) << 3))
        put(hit + 0x2C, "f", gain)
        put(move + 16, "I", move + 80)
        put(move + 80, "I", move + 64)
        put(move + 92, "I", 1)
        put(move + 64, "I", frame)
        put(frame + 4, "I", sprite)
        end = rect + 16 * count
        put(sprite + 0x68, "III", rect, end, end)
        boxes = [[int(next(row)) for _ in range(4)] for _ in range(count)]
        for i, box in enumerate(boxes):
            put(rect + 16 * i, "4i", *box)
        return x, y, facing, damage, boxes

    def contact(source, target, blocked=False, capture=False):
        # Enter at the original function prologue, stopping at the common
        # return path after AL and the contact outputs have been written.
        put(0, "I", 0)
        cpu.mem_write(output, bytes(20))
        put(stack, "7I", 0x2021000, target, output, output + 8, output + 12, output + 16, 1)
        cpu.reg_write(UC_X86_REG_ECX, source)
        cpu.reg_write(UC_X86_REG_ESP, stack)

        def capture_link():
            return (read(source + 0x338, "I")[0], read(target + 0x334, "I")[0],
                    read(source + 0x24, "f")[0], read(target + 0x28, "f")[0])

        if capture == "entry":
            # The s.HK fixture intentionally omits the follow-up attachment
            # animation. Read the original links just before that scan.
            from unicorn import UC_HOOK_CODE
            links = []
            handle = cpu.hook_add(UC_HOOK_CODE, lambda *_: links.append(capture_link()),
                                  begin=0x4A0FB9, end=0x4A0FB9)
            try:
                cpu.emu_start(0x49E470, 0x4A1269, count=100000)
            finally:
                cpu.hook_del(handle)
        else:
            cpu.emu_start(0x49E470, 0x4A1269, count=100000)
        if cpu.reg_read(UC_X86_REG_EIP) != 0x4A1269:
            raise RuntimeError("The original contact procedure did not return")
        accepted = (cpu.reg_read(UC_X86_REG_EAX) & 255) and not read(output + 16, "B")[0]
        x, y = read(output, "ii")
        if accepted and capture:
            # The capture entry consumes the counters and replaces
            # the prior hit reaction before the function returns.
            if capture != "entry":
                links = [capture_link()]
            if links != [(target, source, 1, 1)]:
                raise RuntimeError("Missing original capture link")
        elif accepted:
            counters = (0, 1, 1) if blocked else (1, 0, 1)
            # Target bit 0x10 suppresses source credit even on a
            # successful friendly hit. The helper still gets the source.
            if int(read(target + 0x23C, "f")[0]) & 0x10:
                counters = (0, 0, 0)
            if (read(source + 4, "3f") != counters or not read(target + 0x366, "B")[0] & 1
                    or (blocked and not read(target + 0x366, "B")[0] & 2)
                    or read(target + 0x2E0, "I")[0] != source):
                raise RuntimeError("Unexpected contact flags or incoming entity")
        return int(accepted), x, y

    # The broad 812-row run contains unfinished opponents. Its checks
    # stay intact in the ordinary mode, with a distinct roster-only mode.
    if not roster_only:
        result = subprocess.run([str(args.runner.resolve()), str(args.data.resolve()), "--projectile-clashes"],
                                text=True, capture_output=True, check=True, timeout=180)
    failures = []
    seen = set()
    clashes = set()
    for line in (() if roster_only else result.stdout.splitlines()):
        row = iter(line.split())
        trial, tick, actual, x, y = (int(next(row)) for _ in range(5))
        if (trial, tick) in seen:
            raise ValueError("Duplicate projectile state")
        seen.add((trial, tick))
        entity(a, 1, row)
        entity(b, 2, row)
        if next(row, None) is not None:
            raise ValueError("Extra projectile fields")
        first, second = contact(a, b), contact(b, a)
        if first[0]:
            clashes.add(trial)
        if first != (actual, x, y) or second != first:
            failures.append(dict(trial=trial, tick=tick, original=[first, second], runtime=[actual, x, y]))
    if not roster_only and (len(seen) != 812 or {trial for trial, _ in seen} != set(range(36))):
        raise RuntimeError("Incomplete projectile samples")
    samples, assists, overlapping = set(), 0, 0
    strikes, strike_hits = set(), 0
    filia_samples, filia_hits = set(), 0
    child_pairs, child_trials, child_clashes = set(), set(), set()
    life_cases = set()
    attack_trials, attack_checks = set(), 0
    if (args.assist_trace or args.strike_trace or args.filia_assist_trace or args.filia_clash_trace
            or args.life_trace or args.attacker_trace or args.interception_trace or args.lenny_trace
            or args.wish_trace or args.kick_trace):
        dump = args.dump or args.runner.with_name("skullgirls-foit-dump" + args.runner.suffix)

        def load(name):
            return json.loads(subprocess.check_output([str(dump.resolve()), str(args.data.resolve()),
                                                       name], timeout=60))

        def trico_condition(hit):
            # The Tricobezoar descriptor tests the victim's previous
            # reaction marker. Install this comparison at hit + 24.
            condition, = hit["scripts"][2]
            if not condition[1]:
                raise RuntimeError("Missing Tricobezoar comparison")
            node = 0x200A100
            put(node, "9I", *condition[2], *condition[3], *condition[4], 1, 0, condition[0])
            put(a + 0x500 + 0x24, "I", node)

        # Supply one overlapping attack and hurt rectangle. The trace
        # provides the tick at which the reconstructed poses touched.
        # The original calculates the initial assist damage at 0049f9d3.
        def defense(table):
            move = next(m for m in table["moves"] if m["name"] == "s.Hit")
            frame = next(f for f in move["frames"] if f["flags"] & 1)
            script = frame["script"]
            recovery = next(i for i, e in enumerate(script) if e[4] == [1, 0x41])
            return table["initial"][0x45], script[:recovery + 1]

        def evaluate(e):
            node, done = 0x200A000, 0x2021000
            put(node, "9I", *e[2], *e[3], *e[4], e[1], 0, e[0])
            put(stack, "2I", done, b)
            cpu.reg_write(UC_X86_REG_ECX, node)
            cpu.reg_write(UC_X86_REG_ESP, stack)
            cpu.emu_start(0x48C260, done, count=5000)
            if cpu.reg_read(UC_X86_REG_EIP) != done:
                raise RuntimeError("The original damage expression did not return")

        def fighter_contact(hit, attack, target, right, counter, scale=1, projectile=True,
                            life=15500, form=0, protection=None, point=False, from_assist=False):
            multiplier, script = target
            desc = [hit[k] for k in ("stun", "damage", "chip", "stop", "reaction", "height",
                                     "strength", "hit_flags", "extra_flags", "meter")]
            desc += hit["responses"] + [1, -10, 0, 0, 20]
            filia_child = projectile and protection is not None
            entity(a, 1, iter([100, 0, right, 1, 1, 0, int(projectile), 0] + desc), filia_child)
            entity(b, 2, iter([130 if right else 70, 0, 1 - right, 1, 1, 0, 0, protection or 0] + desc),
                   filia_child)
            if hit["hit_flags"] & 4:
                trico_condition(hit)
            put(a + 0x1000 + 0x110, "f", attack)
            if not projectile:
                put(a + 0x2D4, "I", a)
                put(a + 0x6C, "f", int(not from_assist))
                put(a + 0x110, "f", attack)
            put(a + 0x500 + 4, "f", hit["minimum_scaling"])
            put(b + 0x2D4, "I", b)
            put(b + 0x68, "ff", 1, int(point))
            put(b + 0x114, "f", multiplier)
            put(b + 0x100, "ff", life, life)
            # Leave 15 to the original procedure. A nonlethal hit sets
            # the marker only for the point character at 0049f9e3.
            put(b + 0x210, "f", counter)
            put(a + 0x22C, "f", form)
            put(b + 0x14C, "f", scale)
            put(b + 0x378, "I", 0)
            put(b + 0x364, "B", 0)
            put(b + 0x800 + 0x68, "III", 0, 0, 0)
            put(b + 0x800 + 0x74, "III", b + 0x900, b + 0x910, b + 0x910)
            if not contact(a, b)[0]:
                if filia_child or from_assist:
                    return life, 0, 0
                raise RuntimeError("Expected overlapping reserve contact")
            if read(b + 0x118, "f")[0] != counter:
                raise RuntimeError("Original contact did not preserve the defender's vulnerability")
            stun = read(b + 0xD4, "f")[0]
            # Run the descriptor through its last damage/counter write, then
            # execute the defender's first damage record through life loss.
            # Omit unrelated movement, meter, visual and audio callbacks.
            incoming = hit["scripts"][1]
            last = max((i for i, e in enumerate(incoming)
                        if e[4] in ([1, 0x46], [1, 0x54], [1, 0x5B])), default=-1)
            if filia_child:
                # Use an ordinary standing target with no OTG category.
                # The hit script sets the child flags and victim hitstop.
                definition, index, move = 0x200B000, 0x200C000, 0x200D000
                put(b + 0x2D0, "B", 1)
                put(b + 0x330, "I", definition)
                put(definition + 0x2EC, "I", index)
                put(index, "II", index + 4, move)
                put(b + 0x1C, "f", 0)
                for e in incoming:
                    evaluate(e)
                stun = read(b + 0xD4, "f")[0]
            else:
                for e in incoming[:last + 1]:
                    if e[4][0] == 1:
                        evaluate(e)
            for e in script:
                evaluate(e)
            remaining, red = settle_life(cpu, b, stack)
            if from_assist:
                return remaining, read(a + 0xD0, "f")[0], read(b + 0xD0, "f")[0]
            if point:
                return max(0, remaining), max(0, red), read(b + 0x54, "f")[0]
            return remaining, read(b + 0xD0, "f")[0], stun

        def strike_record(owner, index, frame, variant):
            move = owner["moves"][int(index)]
            record = move["tick"]["frame"] if int(frame) < 0 else move["frames"][int(frame)]
            if int(variant) >= 0:
                record = record["variants"][int(variant)]
            return record["hit"]

        def first_hit(table, child, move):
            for frame in table["children"][child]["moves"][move]["frames"]:
                for record in [frame] + frame["variants"]:
                    if record.get("hit"):
                        yield record["hit"]

    if args.life_trace:
        moves = load("filia")["moves"]
        receiver = defense(load("parasoul"))
        for line in args.life_trace.read_text(encoding="utf-8-sig").splitlines():
            index, frame, life, counter, current, red = map(int, line.split())
            key = index, frame, life, counter
            if key in life_cases:
                raise ValueError("Duplicate life record")
            life_cases.add(key)
            hit = moves[index]["frames"][frame]["hit"]
            remaining, recoverable, marker = fighter_contact(hit, 1, receiver, 1, counter,
                                                             projectile=False, life=life, point=True)
            if (current, red) != (remaining, recoverable) or marker != bool(hit["hit_flags"] & 32):
                failures.append(dict(life=key, original=[remaining, recoverable, marker], runtime=[current, red]))
        if len(life_cases) != 90:
            raise RuntimeError("Incomplete life records")
    if args.assist_trace:
        peacock, parasoul = load("peacock"), load("parasoul")
        attacks = {167: (peacock, next(first_hit(peacock, 22, 0))),
                   193: (peacock, next(first_hit(peacock, 29, 0))),
                   210: (parasoul, list(first_hit(parasoul, 32, 2))[2])}
        reserves = {}
        for line in args.assist_trace.read_text(encoding="utf-8-sig").splitlines():
            name, move, right, delay, tick, other, leave, amount, stop, stun, bank, enemy, counter = line.split()
            key = name, int(move), int(right), int(delay)
            if key in samples:
                raise ValueError("Duplicate assist scenario")
            samples.add(key)
            if int(tick) < 0:
                if float(amount) or int(stun):
                    failures.append(dict(assist=line, original="no contact"))
                continue
            if name not in reserves:
                reserves[name] = defense(load(name))
            owner, hit = attacks[int(move)]
            remaining, _, hold = fighter_contact(hit, owner["initial"][0x44], reserves[name], int(right),
                                                 float(counter))
            expected = 15500 - remaining, hold
            assists += 1
            overlapping += tick == other
            if (float(amount), int(stun)) != expected:
                failures.append(dict(assist=line, original=expected))
        expected = {(name, move, side, delay) for name in reserves for move in attacks
                    for side in (0, 1) for delay in (0, 8, 16, 24)}
        if samples != expected or len(reserves) != 18:
            raise RuntimeError("Incomplete roster assist samples")
    if args.strike_trace:
        # Validate each strike against the actual installed descriptor.
        # The incoming scale and the record selected by the attacker are
        # measured in the reconstruction, as are the hit and miss ticks.
        target = defense(load("filia"))
        previous = None
        attackers = set()
        for line in args.strike_trace.read_text(encoding="utf-8-sig").splitlines():
            name, right, distance, delay, button, other, count, *values = line.split()
            key = name, int(right), int(distance), int(delay), int(button)
            if len(values) != 11 * int(count) or key in strikes:
                raise ValueError("Invalid strike scenario")
            strikes.add(key)
            if previous != name:
                owner = load(name)
                previous = name
            for i in range(0, len(values), 11):
                tick, index, frame, variant, scale, life, after, stop, stun, counter, form = values[i:i + 11]
                hit = strike_record(owner, index, frame, variant)
                remaining, _, _ = fighter_contact(hit, owner["initial"][0x44], target,
                                                  int(right), float(counter), float(scale), False,
                                                  float(life), float(form))
                expected = struct.pack("<f", remaining)
                if expected != struct.pack("<f", float(after)):
                    failures.append(dict(strike=key, tick=tick, original=struct.unpack("<f", expected)[0],
                                         runtime=float(after)))
                strike_hits += 1
                attackers.add(name)
        expected = {(name, side, distance, delay, button) for name in attackers for side in (0, 1)
                    for distance in (225, 300, 450, 650) for delay in (12, 20) for button in (16, 32)}
        if strikes != expected or len(attackers) != 18:
            raise RuntimeError("Incomplete roster strike samples")
    if args.attacker_trace:
        target = defense(load("cerebella"))
        previous = None
        controls = {}
        for line in args.attacker_trace.read_text(encoding="utf-8-sig").splitlines():
            name, side, distance, mode, tick, index, frame, variant, form, loss, stop, freeze, stun, guard = line.split()
            key = name, int(side), int(distance)
            if (*key, int(mode)) in attack_trials:
                raise ValueError("Duplicate reserve attack")
            attack_trials.add((*key, int(mode)))
            if previous != name:
                owner = load(name)
                previous = name
            # The neutral trial supplies the overlap and the descriptor,
            # including on a strike-immune target where no hit is recorded.
            if mode == "0":
                controls[key] = (index, frame, variant, form) if int(tick) >= 0 else None
            if mode == "1" or controls[key] is None:
                continue
            index, frame, variant, form = controls[key]
            hit = strike_record(owner, index, frame, variant)
            health, attacker_stop, defender_stop = fighter_contact(
                hit, owner["initial"][0x44], target, int(side), 0, projectile=False, form=float(form),
                protection={"0": 0, "2": 3, "3": 32}[mode], point=True, from_assist=True)
            expected = 15500 - health, attacker_stop, defender_stop
            if (int(loss), int(stop), int(freeze)) != expected:
                failures.append(dict(attack=line, original=expected))
            attack_checks += 1
        if len(attack_trials) != 432 or len(controls) != 108 or attack_checks != 210:
            raise RuntimeError("Incomplete reserve attack samples")
    if args.filia_assist_trace or args.filia_clash_trace or args.interception_trace:
        filia = load("filia")
        spike = filia["children"][0]["moves"][0]["frames"][6]
        ball = filia["children"][3]["moves"][1]["frames"]
        # The separate Ringlet comparison verifies this variant selection.
        hits = [spike["variants"][i]["hit"] for i in (1, 0)]
        hits.extend(next(v["hit"] for v in ball[i]["variants"] if v["hit"]) for i in (3, 4))
    if args.filia_clash_trace:
        flights = tricobezoar_flights(args.exe, dump, args.data)
        ball_ages = set()
        ball_rows = 0
        for line in args.filia_clash_trace.read_text(encoding="utf-8-sig").splitlines():
            row = iter(line.split())
            trial, tick, actual, x, y, kind = (int(next(row)) for _ in range(6))
            if (trial, tick) in child_pairs or kind not in (0, 1, 2):
                raise ValueError("Invalid Filia pair")
            child_pairs.add((trial, tick))
            child_trials.add(trial)
            # paired_filia loops over seven moves, both directions, both
            # children and six delays. The trace stores pose boxes, not IDs.
            right = trial // 12 % 2 == 0
            age = tick - (16 + 8 * (trial % 6))
            if not 0 <= trial < 168 or age < 0 or trial // 6 % 2 != bool(kind):
                raise ValueError(f"Invalid Filia projectile setup at {trial}, tick {tick}")
            sample = entity(a, 1, row, kind != 0)
            if kind:
                if kind != (1 if age == 0 else 2) or sample != flights.get((right, age)):
                    raise ValueError(f"Unexpected Tricobezoar state at {trial}, tick {tick}, age {age}")
                ball_ages.add((right, age))
                ball_rows += 1
            entity(b, 2, row)
            if next(row, None) is not None:
                raise ValueError("Extra Filia pair fields")
            if kind:
                trico_condition(hits[kind + 1])
            first, second = contact(a, b), contact(b, a)
            if first[0]:
                child_clashes.add(trial)
            if first != (actual, x, y) or second != first:
                failures.append(dict(filia=trial, tick=tick, original=[first, second], runtime=[actual, x, y]))
        # In 28 further setups one shot had expired before the other
        # activated. Those trials have no pair to submit to the original.
        balls = {t for t in child_trials if t // 6 % 2}
        if (len(child_pairs) - ball_rows != 752 or ball_rows != 643 or ball_ages != flights.keys()
                or len(child_trials - balls) != 70 or len(balls) != 70
                or len(child_clashes - balls) != 30 or len(child_clashes & balls) != 40):
            raise RuntimeError("Incomplete Filia projectile pairs")
    if args.filia_assist_trace:
        targets = {}
        for line in args.filia_assist_trace.read_text(encoding="utf-8-sig").splitlines():
            name, side, kind, mode, mask, marker, loss, point, stop, stun = line.split()
            key = name, int(side), int(kind), int(mode)
            if key in filia_samples:
                raise ValueError("Duplicate Filia reserve sample")
            filia_samples.add(key)
            if name not in targets:
                targets[name] = defense(load(name))
            remaining, freeze, hold = fighter_contact(hits[int(kind)], filia["initial"][0x44],
                                                       targets[name], int(side), float(marker),
                                                       protection=float(mask))
            expected = 15500 - remaining, freeze, hold
            if (float(loss), int(stop), int(stun)) != expected:
                failures.append(dict(child=line, original=expected))
            filia_hits += remaining < 15500
        expected = {(name, side, kind, mode) for name in targets for side in (0, 1)
                    for kind in range(4) for mode in range(3)}
        if filia_samples != expected or len(targets) != 18:
            raise RuntimeError("Incomplete Filia reserve samples")
    guards = set()
    interceptions = protected_points = 0
    if args.interception_trace:
        from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_ESI

        def protects_owner(owner_x):
            # After 0049e470 accepts the contact, the first pass adds
            # exclusions for the point and for the creating fighter. Use
            # the same fighter for both relations in these solo fixtures.
            pairs = output + 0x200
            put(b + 0x1000 + 0x2FC, "i", owner_x)
            put(stack - 0x120, "I", a)
            put(stack - 0x180, "II", pairs, pairs + 32)
            cpu.reg_write(UC_X86_REG_ESI, b)
            cpu.reg_write(UC_X86_REG_EBP, stack)
            cpu.reg_write(UC_X86_REG_ESP, stack - 0x800)
            cpu.reg_write(UC_X86_REG_EAX, pairs)
            cpu.emu_start(0x58E066, 0x58E196, count=200)
            end, = read(stack - 0x180, "I")
            if cpu.reg_read(UC_X86_REG_EIP) != 0x58E196 or end not in (pairs, pairs + 16):
                raise RuntimeError("Unexpected helper exclusion list")
            if end != pairs and read(pairs, "4I") != (a, b + 0x1000) * 2:
                raise RuntimeError("Unexpected protected owner")
            return int(end != pairs)

        for line in args.interception_trace.read_text(encoding="utf-8-sig").splitlines():
            row = iter(line.split())
            trial, kind, tick, accepted, covers, owner_x, gx, gy, right = (int(next(row)) for _ in range(9))
            if (trial, tick) in guards:
                raise ValueError("Duplicate helper sample")
            if roster_only and kind != (210 if trial in (0, 5) else (trial - 10) % 3):
                raise ValueError(f"Wrong projectile in helper trial {trial}")
            guards.add((trial, tick))
            sx, sy, flags, projectile, mask, multiplier, scale = (float(next(row)) for _ in range(7))
            damage, stop, stun, x, y = (float(next(row)) for _ in range(5))
            count = int(next(row))
            if not 0 <= count <= 32 or not int(flags) & 0x40000:
                raise ValueError("Unexpected helper data")
            hurt = [int(next(row)) for _ in range(4 * count)]
            entity(a, 1, row, kind in (1, 2))
            if next(row, None) is not None:
                raise ValueError("Extra helper fields")
            if kind in (1, 2):
                trico_condition(hits[kind + 1])
            entity(b, 2, iter([gx, gy, right, sx, sy, flags, projectile, mask] + [0] * 15))
            put(b + 0x378, "I", 0)
            put(b + 0x364, "B", 0)
            put(b + 0x114, "f", multiplier)
            put(b + 0x14C, "f", scale)
            put(b + 0x800 + 0x68, "III", 0, 0, 0)
            rect = b + 0x900
            end = rect + 16 * count
            put(b + 0x800 + 0x74, "III", rect, end, end)
            if count:
                put(rect, "i" * len(hurt), *hurt)
            ok, px, py = contact(a, b)
            block = protects_owner(owner_x) if ok else 0
            interceptions += ok
            protected_points += block
            expected = [ok, block, px if ok else 0, py if ok else 0, read(b + 0x150, "f")[0],
                        *read(b + 0xD0, "2f")]
            actual = [accepted, covers, x, y, damage, stop, stun]
            if struct.pack("<7f", *actual) != struct.pack("<7f", *expected):
                failures.append(dict(helper=trial, tick=tick, original=expected, runtime=actual))
        if roster_only:
            expected = {(t, i) for t in (0, 5) for i in range(31, 35)}
            expected.update((t, i) for t in range(10, 46) for i in range(16))
            if guards != expected:
                raise RuntimeError("Incomplete mirror and Filia helper samples")
        elif len(guards) != 748 or {trial for trial, _ in guards} != set(range(46)):
            raise RuntimeError("Incomplete helper samples")
    bubble_samples, bubble_trials, bubble_hits = set(), set(), 0
    if args.bubble_trace:
        for line in args.bubble_trace.read_text(encoding="utf-8-sig").splitlines():
            row = iter(line.split())
            trial, tick, side, accepted, px, py = (int(next(row)) for _ in range(6))
            damage, stop, stun, pause, hits, blocks, contacts = (float(next(row)) for _ in range(7))
            x, y, facing = (int(next(row)) for _ in range(3))
            sx, sy, flags, projectile, mask, multiplier, scale = (float(next(row)) for _ in range(7))
            count = int(next(row))
            if not 0 <= count <= 32 or (trial, tick) in bubble_samples or int(flags) & 0x1A != 0x1A:
                raise ValueError("Unexpected Bobblin' Bubble state")
            bubble_samples.add((trial, tick))
            bubble_trials.add(trial)
            hurt = [int(next(row)) for _ in range(4 * count)]
            entity(a, side + 1, row)
            if next(row, None) is not None:
                raise ValueError("Unexpected bubble contact fields")
            put(a + 0x2D4, "I", a)
            put(a + 0x6C, "f", 1)
            entity(b, side + 1, iter([x, y, facing, sx, sy, flags, projectile, mask] + [0] * 15))
            put(b + 0x2D4, "I", a)
            put(b + 0x378, "I", 0)
            put(b + 0x364, "B", 0)
            put(b + 0x114, "f", multiplier)
            put(b + 0x14C, "f", scale)
            rect = b + 0x900
            end = rect + 16 * count
            put(b + 0x800 + 0x74, "III", rect, end, end)
            if count:
                put(rect, "i" * len(hurt), *hurt)
            ok, qx, qy = contact(a, b)
            bubble_hits += ok
            expected = [ok, qx if ok else 0, qy if ok else 0, read(b + 0x150, "f")[0],
                        *read(b + 0xD0, "2f"), read(a + 0xD0, "f")[0], *read(a + 4, "3f")]
            actual = [accepted, px, py, damage, stop, stun, pause, hits, blocks, contacts]
            if struct.pack("<10f", *actual) != struct.pack("<10f", *expected):
                failures.append(dict(bubble=trial, tick=tick, original=expected, runtime=actual))
        if len(bubble_samples) != 88 or bubble_trials != set(range(80)) or bubble_hits != 72:
            raise RuntimeError("Incomplete Bobblin' Bubble samples")

    lenny_inputs = set()
    if args.lenny_trace:
        bomb = load("peacock")["children"][52]
        explosion = bomb["moves"][5]
        hit = next(v["hit"] for f in explosion["frames"] for v in [f] + f["variants"] if v.get("hit"))
        desc = [hit[k] for k in ("stun", "damage", "chip", "stop", "reaction", "height",
                                 "strength", "hit_flags", "extra_flags", "meter")]
        desc += hit["responses"] + [1, -10, 0, -20, 20]
        # Initialize the original Lenny name check. Keep the fixture
        # overlapping to isolate the protection and owner tests.
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.emu_start(0x41DE70, 0x41DE84, count=2000)
        if cpu.reg_read(UC_X86_REG_EIP) != 0x41DE84:
            raise RuntimeError("Lenny name was not initialized")
        for line in args.lenny_trace.read_text(encoding="utf-8-sig").splitlines():
            fields = line.split()
            key = tuple(map(int, fields[:7]))
            side, right, facing, from_right, air, control, protection = key
            if key in lenny_inputs:
                raise ValueError("Duplicate Lenny case")
            lenny_inputs.add(key)
            blocked = int(control == 1)
            a_flags, projectile = bomb["initial"][0x8F:0x91]
            x = 115 if from_right else 85
            entity(a, side + 1, iter([x, 0, facing, 1, 1, a_flags, projectile, 0] + desc), True)
            entity(b, side + 1, iter([100, 0, right, 1, 1, 0, 0, protection] + desc), True)
            put(a + 0x2D4, "I", b)
            put(a + 0xBC, "I", 0x0CF0FE55)
            put(b + 0x2D4, "I", b)
            put(b + 0x2D8, "I", b + 0x1000)
            put(b + 0x6C, "f", 1)
            put(b + 0x14, "f", 1 - air)
            put(b + 0xF0, "f", 3 if blocked else 0)
            put(b + 0x366, "B", 64)
            put(b + 0x378, "I", 0)
            put(b + 0x364, "B", 0)
            put(b + 0x868, "III", 0, 0, 0)
            put(b + 0x874, "III", b + 0x900, b + 0x910, b + 0x910)
            put(a + 0x504, "f", hit["minimum_scaling"])
            ok, _, _ = contact(a, b, blocked)
            if ok and read(b + 0x37C, "I")[0] != b:
                raise RuntimeError("Unexpected Lenny recoil target")
            if tuple(map(int, fields[7:9])) != (ok, ok * blocked):
                failures.append(dict(lenny_contact=key, original=(ok, ok * blocked)))
        if lenny_inputs != {(s, r, f, x, y, g, p) for s in (0, 1) for r in (0, 1)
                            for f in (0, 1) for x in (0, 1) for y in (0, 1) for g in (0, 1, 2) for p in (0, 3, 32)}:
            raise RuntimeError("Incomplete Lenny samples")
    wishes = captures = 0
    if args.wish_trace:
        wishes, captures = compare_wishes(args.wish_trace, load, cpu, a, b, stack, put, read, entity, contact, failures)
    kicks = {}
    if args.kick_trace:
        kicks = compare_kicks(args.kick_trace, load, cpu, a, b, stack, put, read, entity, contact, failures)
    report = dict(sha256=VERIFIED, kicks=kicks, pairs=len(seen), ordered_checks=2 * len(seen),
                  trials=0 if roster_only else 36,
                  wish_trials=wishes, wish_captures=captures,
                  lenny_contacts=len(lenny_inputs), bubble_samples=len(bubble_samples), bubble_hits=bubble_hits,
                  helper_pairs=len(guards), interceptions=interceptions, protected_points=protected_points,
                  life_cases=len(life_cases), filia_scenarios=len(filia_samples), filia_hits=filia_hits,
                  filia_pairs=len(child_pairs), filia_trials=len(child_trials), filia_clashes=len(child_clashes),
                  assist_scenarios=len(samples), assist_hits=assists, simultaneous=overlapping,
                  attacker_scenarios=len(attack_trials), attacker_checks=attack_checks,
                  strike_scenarios=len(strikes), strike_hits=strike_hits,
                  clashes=len(clashes), mismatches=len(failures), examples=failures[:8])
    if roster_only:
        report["scope"] = "Parasoul mirror and Filia helper contacts"
        report["helper_trials"] = len({trial for trial, *_ in guards})
        report["runner_sha256"] = hashlib.sha256(args.runner.read_bytes()).hexdigest()
        report["trace_sha256"] = hashlib.sha256(args.roster_interception_trace.read_bytes()).hexdigest()
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
