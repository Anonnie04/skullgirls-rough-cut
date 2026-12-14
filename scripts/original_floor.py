"""Check flat-floor contact in the installed x86 executable, including both axes."""

import random
import struct
import subprocess

from original_commands import install_condition


class OriginalFloor:
    def __init__(self, cpu, entity, stack, floor=0):
        self.cpu, self.entity, self.stack = cpu, entity, stack
        self.stop = entity + 0x9000
        stage = entity + 0x6000
        self.put(0xC5D9F8, "I", stage)
        self.put(stage + 0x10, "i", 3750)
        self.put(stage + 0x20, "3I", stage + 0x100, stage + 0x110, stage + 0x110)
        self.set_floor(floor)

    def set_floor(self, floor):
        self.floor = floor
        stage = self.entity + 0x6000
        self.put(stage + 0x18, "i", floor)
        # 004b57f0 appends a base rectangle even without a RECT line.
        # Actors can start beyond the visible walls, e.g. George's kart.
        self.put(stage + 0x100, "4i", floor, min(floor - 1, -1), -1000000, 3750 + 1000000)

    def put(self, address, fmt, *values):
        self.cpu.mem_write(address, struct.pack("<" + fmt, *values))

    def get(self, offset, fmt):
        return struct.unpack("<" + fmt, self.cpu.mem_read(self.entity + offset, struct.calcsize("<" + fmt)))

    def run(self, start, end):
        from unicorn.x86_const import UC_X86_REG_EIP
        self.cpu.emu_start(start, end, count=10000)
        if self.cpu.reg_read(UC_X86_REG_EIP) != end:
            raise RuntimeError(f"Original floor check did not return from {start:#x}")

    def step(self, x, y, vx, vy, offset, support, gravity, drag, mode, facing, displacement=(0, 0),
             *, collide=True, bounds=None):
        from unicorn.x86_const import (UC_X86_REG_ECX, UC_X86_REG_ESI, UC_X86_REG_EBP,
                                       UC_X86_REG_ESP, UC_X86_REG_XMM4, UC_X86_REG_MXCSR)
        cpu, actor, stack = self.cpu, self.entity, self.stack
        cpu.mem_write(actor, bytes(0x400))
        self.put(actor + 0xD8, "fff", gravity, drag, facing)
        self.put(actor + 0xEC, "f", mode)
        self.put(actor + 0x238, "f", offset)
        self.put(actor + 0x278, "ff", vx, vy)
        self.put(actor + 0x288, "ff", int(collide), int(bounds is not None))
        if bounds is not None:
            self.put(actor + 0x2360, "4i", *bounds)
        self.put(actor + 0x2D4, "I", actor)
        # The stage loader copies BottomClearance into stage + 18h.
        # Only the host reports coordinates relative to that floor.
        # Quantize the sampled relative input just as the C++ runner
        # reads it before translating it to the stage coordinate system.
        y = number(bits(number(bits(y)) + self.floor))
        self.put(actor + 0x2F4, "ffii", x, y, int(x), int(y))
        self.put(actor + 0x328, "ff", *displacement)
        self.put(actor + 0x330, "I", actor + 0x2000)
        self.put(actor + 0x346, "H", int(support))
        cpu.reg_write(UC_X86_REG_ESI, actor)
        cpu.reg_write(UC_X86_REG_ESP, stack - 0x400)
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_XMM4, 0)
        cpu.reg_write(UC_X86_REG_MXCSR, 0x1F80)
        self.run(0x49BA6C, 0x49BB7D)
        dx, dy = self.get(0x328, "ff")
        self.put(stack, "Iff", self.stop, dx, dy)
        cpu.reg_write(UC_X86_REG_ESP, stack)
        cpu.reg_write(UC_X86_REG_ECX, actor)
        self.run(0x49C840, self.stop)
        x, world_y = self.get(0x2F4, "ff")
        return (x, number(bits(world_y - self.floor)), *self.get(0x278, "ff"), *self.get(0x346, "H"))


def bits(value):
    return struct.unpack("<I", struct.pack("<f", value))[0]


def number(value):
    return struct.unpack("<f", struct.pack("<I", value))[0]


def compare_floor(native, runner, roster, mismatches):
    cases = []
    rng = random.Random(0x49C840)
    for profile in roster:
        gravity = number(profile["gravity_bits"])
        drag = number(profile["friction_bits"])
        for facing in (1, -1):
            for mode in range(5):
                for offset in (0, 20, 63.5, 110, -30, -160):
                    for y, vx, vy, support in (
                        (6.5, 15, -20, 0), (-13.5, 15, -21.5, 0), (5-offset, 7, -5, 0),
                        (12.002847671508789-offset, 0, -19.83205795288086, 0),
                        (-offset, -13, -4, 1), (-offset, 7, 14, 1), (-offset, 8, 0, 1),
                        (0, 0, 0, 0), (rng.uniform(-10, 25)-offset, rng.uniform(-30, 30),
                                       rng.uniform(-40, -1), 0)):
                        cases.append((profile["name"], (1500.25, y, vx, vy, offset, support,
                                                        gravity, drag, mode, facing)))

    # Double's light Hornet Bomber lands at the full length of the
    # step. Parasoul's medium shot hits the floor one sixth of the way.
    for sign in (-1, 1):
        cases.append(("double", (1104.125, 15, 20, -15, 0, 0, 2, 1.5, 2, sign)))
        cases.append(("parasoul", (1875 - sign * 100, 34, 29, -24, -30, 0, 0, 1, 0, sign)))
    cases = [(name, (*values, floor)) for floor in (0, 64, 145, 210) for name, values in cases]

    def fields(values):
        x, y, vx, vy, offset, support, gravity, drag, mode, facing, floor = values
        return (gravity, drag, mode, facing, vx, vy, x, y, offset, support, floor)

    lines = "".join(" ".join(str(bits(v)) for v in fields(values)) + "\n" for _, values in cases)
    result = subprocess.run([runner, "--floor"], input=lines, text=True, check=True,
                            capture_output=True, timeout=120)
    actual = result.stdout.splitlines()
    if len(actual) != len(cases):
        raise RuntimeError("Invalid floor comparison count")
    errors = 0
    for (name, values), line in zip(cases, actual):
        if values[-1] != native.floor:
            native.set_floor(values[-1])
        original = native.step(*values[:-1])
        expected = list(map(bits, original[:4])) + [original[4]]
        observed = list(map(int, line.split()))
        if expected != observed:
            errors += 1
            if len(mismatches) < 20:
                mismatches.append(dict(floor=name, case=values, original=expected, actual=observed))
    native.set_floor(0)
    return len(cases), errors


class AirRecords:
    """Execute the motion assignments and predicates of a whiffed jumping attack.

    Each trial starts with the measured position and velocity of a normal
    jump. The original clock and predicates choose records until contact.
    The opponent remains grounded and out of range.
    """

    def __init__(self, native, fighter, right, button, x, y, vx, vy):
        self.native, self.fighter = native, fighter
        self.right, self.sign = right, 1 if right else -1
        self.button = button
        self.pose = 0
        self.actor = native.entity + 0xA000
        defaults, enemy = self.actor + 0x1000, self.actor + 0x2000
        self.args, self.code = self.actor + 0x3000, self.actor + 0x4000
        self.history, self.inputs = self.actor + 0x5000, self.actor + 0x5100
        self.results = self.actor + 0x5900
        native.cpu.mem_write(self.actor, bytes(0x6000))
        initial = fighter["initial"]
        for address in (self.actor, defaults):
            native.put(address, f"{len(initial)}f", *initial)
        native.put(self.actor + 0x2E8, "I", defaults)
        native.put(self.actor + 0x2D4, "II", self.actor, enemy)
        native.put(enemy + 0x2D4, "II", enemy, self.actor)
        native.put(enemy + 0x14, "f", 1)
        native.put(enemy + 0x14C, "f", 1)
        native.put(self.actor + 0x330, "I", defaults + 0x400)
        end = self.inputs + 64 * 28
        native.put(self.history, "4I", self.inputs, end, end, 63)
        self.neutral = bytes([8, 10, 10] + [4] * 15 + [0] * 10)
        native.cpu.mem_write(self.inputs, self.neutral * 64)
        # Jump_Start sets NormalJump and restores DashesLeft from the definition.
        for k, v in ((0x05, 0), (0x17, self.sign), (0x38, self.sign), (0x3E, 1), (0x7E, 1),
                     (0x9E, vx * self.sign), (0x9F, vy), (0xA0, x), (0xA1, y)):
            self.set(k, v)

    def set(self, slot, value):
        self.native.put(self.actor + 4 * slot, "f", value)

    def slot(self, slot):
        return struct.unpack("<f", self.native.cpu.mem_read(self.actor + 4 * slot, 4))[0]

    def apply(self, expressions):
        # Only writes to the point fighter and its flags affect these flights.
        self.dispatch([e for e in expressions if e[4][0] in (1, 32)])

    def dispatch(self, script):
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
        native = self.native
        if not script:
            return
        if len(script) * 36 > 0x1000:
            raise ValueError("Unexpected jump script length")
        for i, (op, test, left, other, dest) in enumerate(script):
            following = self.code + 36 * (i + 1) if i + 1 < len(script) else 0
            native.put(self.code + 36 * i, "9I", *left, *other, *dest, int(test), following, op)
        native.put(native.stack, "II", native.stop, self.code)
        native.cpu.reg_write(UC_X86_REG_ECX, self.actor)
        native.cpu.reg_write(UC_X86_REG_ESP, native.stack)
        native.run(0x4918C0, native.stop)

    def matches(self, condition, *, buffered=False):
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP
        native = self.native
        install_condition(native.cpu, self.args, condition, buffered=buffered)
        native.put(native.stack, "7I", native.stop, self.history, 0, self.right, self.actor,
                   self.results, self.results + 4)
        native.cpu.reg_write(UC_X86_REG_ESP, native.stack)
        native.cpu.reg_write(UC_X86_REG_ECX, self.args)
        native.run(0x46DC00, native.stop)
        return bool(native.cpu.reg_read(UC_X86_REG_EAX) & 255)

    def enter(self, index):
        # Supply the record pointers, durations and clock used at 0049a0c1.
        native = self.native
        self.current, self.previous = index, 0
        for slot in (0x36, 0x37):
            self.set(slot, self.fighter["initial"][slot])
        self.set(0x8E, 0)
        self.move = self.fighter["moves"][index]
        frames = self.move["frames"]
        if not frames or len(frames) > 512:
            raise ValueError("Unexpected flight clip length")
        self.definition = native.entity + 0x11000
        clip, records = self.definition + 0x40, self.definition + 0x100
        native.put(self.actor + 0x3A4, "ii", -1, 0)
        native.put(self.definition + 0x10, "I", clip)
        native.put(clip, "I", records)
        native.put(clip + 12, "H", len(frames))
        for i, frame in enumerate(frames):
            address = records + 0x1000 + 64 * i
            native.put(records + i * 4, "I", address)
            native.put(address + 0x18, "H", frame["ticks"])

    def clock(self):
        from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_ECX
        native = self.native
        native.cpu.reg_write(UC_X86_REG_EDI, self.actor)
        native.cpu.reg_write(UC_X86_REG_ECX, self.definition)
        native.run(0x49A0C1, 0x49A139)
        return struct.unpack("<i", native.cpu.mem_read(self.actor + 0x3A4, 4))[0]

    def run_record(self, record):
        move = self.move
        fresh = record >= self.previous
        frame = move["frames"][record]
        self.set(0x3A, 0)
        self.apply(move["script"])
        if fresh or not frame["flags"] & 1:
            self.apply(frame["script"])
        duration = frame["ticks"]
        if frame["sprites"][1] > 1:
            self.pose = frame["sprites"][1]
        for variant in frame["variants"]:
            if not self.matches(variant["condition"]):
                continue
            if fresh or not variant["flags"] & 1:
                self.apply(variant["script"])
            if variant.get("duration") is not None:
                duration = variant["duration"]
        tick = move.get("tick")
        if tick:
            if self.matches(tick["condition"]):
                self.apply(tick["frame"]["script"])
            for variant in tick["frame"]["variants"]:
                if self.matches(variant["condition"]):
                    self.apply(variant["script"])
        remaining, old = struct.unpack("<ii", self.native.cpu.mem_read(self.actor + 0x3A8, 8))
        if duration != old:
            self.native.put(self.actor + 0x3A8, "ii", max(0, remaining + duration - old), duration)
        self.previous = record + 1

    def advance(self, tick):
        current = bytearray(self.neutral)
        if tick < 2:
            # A one-tick tap, followed by release. These variants read
            # only the current sample.
            current[3 + self.button] = current[3 + (7 if self.button < 3 else 6)] = tick
        self.native.cpu.mem_write(self.inputs + 63 * 28, bytes(current))
        x = self.slot(0xA0)
        # Use default successors for these released-button whiffs. In
        # particular, j.HP_Branch skips Cerebella's held-button glide.
        for _ in range(64):
            record = self.clock()
            if record >= len(self.move["frames"]):
                self.enter(self.move["successor"])
                record = self.clock()
            self.run_record(record)
            if self.slot(0x3A) == 0:
                break
        else:
            raise ValueError("Nonterminating flight marker sequence")
        x += self.sign * (self.slot(0xA0) - x)
        offset = self.slot(0x8E)
        x, y, vx, vy, hit = self.native.step(x, self.slot(0xA1), self.slot(0x9E), self.slot(0x9F),
                                            offset, 0, self.slot(0x36), self.slot(0x37),
                                            self.slot(0x3B), self.sign)
        self.set(0x9E, vx)
        self.set(0x9F, vy)
        self.set(0xA0, x)
        self.set(0xA1, y)
        return x, y, vy, offset, hit


def compare_jumps(native, path, load, mismatches):
    native.set_floor(64)
    from collections import defaultdict
    trials = defaultdict(list)
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        name, right, direction, height, button, tick, *data = line.split()
        key = name, int(right), int(direction), int(height), int(button)
        if len(data) != 15 or int(tick) != len(trials[key]):
            raise ValueError(f"Malformed air attack trace {key} at {tick}")
        trials[key].append((*map(float, data[:8]), *map(int, data[8:])))
    names = {k[0] for k in trials}
    if len(names) != 18 or set(trials) != {(n, r, d, h, b) for n in names for r in (0, 1)
                                           for d in (-1, 0, 1) for h in (130, 40) for b in range(6)}:
        raise ValueError("Incomplete jump trace")
    errors = samples = guard_tests = 0
    moves = set()
    # In these default-resource fixtures Beowulf has his chair and Peacock
    # is no longer holding a direction when the medium kick starts.
    attack_names = (("j.WP", "j.LP", "j.Jab"), ("j.MP", "j.Strong"),
                    ("j.HP_Chair", "j.HP", "j.Fierce"), ("j.WK", "j.LK", "j.Short"),
                    ("j.MK_ForReal", "j.MK", "j.Fwd"), ("j.HK", "j.RH"))
    last = None
    for key, frames in trials.items():
        name, right, direction, height, button = key
        if name != last:
            fighter = load(name)
            indices = {entry["name"]: i for i, entry in enumerate(fighter["moves"])}
            last = name
        first = next(indices[m] for m in attack_names[button] if m in indices)
        if len(frames) < 4 or [v[-4] for v in frames[-4:]] != [0, 1, 2, 3]:
            raise ValueError(f"Invalid attack or landing sequence {key}")
        for frame in frames[-3:]:
            if frame[-1] != int(bool(frame[-2])):
                raise ValueError(f"Unexpected guard result in {key}")
            guard_tests += 1
        moves.add((name, first))
        active = AirRecords(native, fighter, right, button, *frames[0][:4])
        if name == "umbrella":
            # Hunger_Manager_Loop has already published the default tier
            # before the input. At 444, the 223 and 777 limits give tier 3.
            if not 223 <= fighter["initial"][0x6A] < 777 or fighter["initial"][0x64] != 0:
                raise ValueError("Unexpected default Hunger state")
            active.set(0x68, 3)
        active.enter(first)
        for tick, frame in enumerate(frames[:-3]):
            x, y, vy, offset, contact = active.advance(tick)
            expected = (*map(bits, (x, y, vy, offset)), contact, active.current, active.pose)
            actual = (*map(bits, frame[4:8]), int(frame[-4] == 0), frame[8], frame[10])
            # Filia stores the next visible record instead of the current one.
            if name != "filia":
                expected += (active.previous,)
                actual += (frame[9],)
            samples += 1
            if actual != expected:
                errors += 1
                if len(mismatches) < 20:
                    mismatches.append(dict(jump=key, tick=tick, original=expected, actual=actual))
    if len(moves) != 108:
        raise RuntimeError("Unexpected jump coverage")
    return dict(trials=len(trials), moves=len(moves), samples=samples, errors=errors, guard_tests=guard_tests)
