"""Compare repeat inputs against the original animation clocks and command scans."""

from itertools import product
import struct

from original_commands import install_condition
from original_floor import AirRecords, OriginalFloor


class Followup(AirRecords):
    def __init__(self, native, fighter, index, facing, button=2, target=None):
        super().__init__(native, fighter, facing, button, 1000, 0, 0, 0)
        self.bullet = target is None
        self.enter(index)
        self.set(1, 0)
        self.set(3, 0)
        self.set(5, 1)
        self.set(0x3E, 2)
        self.set(0x1B, 1)
        self.set(0xA8, 0)
        self.flags = self.actor + 0x700
        links = self.flags + 0x100
        native.put(self.actor + 0x2EC, "I", self.definition)
        native.put(self.actor + 0x394, "I", self.flags)
        native.put(self.actor + 0x3B4, "4I", self.inputs, self.inputs + 64 * 28, self.inputs + 64 * 28, 63)
        if self.bullet and index == 169:
            return
        # Keep the authored order of alternatives for the requested follow-up.
        self.commands = [link["condition"] for link in self.move["transitions"]
                         if link["target"] == (index + 1 if target is None else target)]
        if not 1 <= len(self.commands) <= 5:
            raise ValueError("Unexpected follow-up command count")
        for i, condition in enumerate(self.commands):
            node = native.entity + 0x16000 + 1024 * i
            install_condition(native.cpu, node, condition, buffered=True)
            native.put(links + 4 * i, "I", node)
        native.put(self.definition + 2, "HII", len(self.commands), 0, links)

    def apply(self, script):
        # These are the immediate-record flag and the gate used by both follow-ups.
        super().apply([e for e in script if e[4] in ([1, 0x3A], [1, 0xA8])])

    def timeline(self):
        checks, shots = [], []
        tick = 0
        for _ in range(200):
            record = self.clock()
            if record >= len(self.move["frames"]):
                if self.bullet and len(shots) != 1:
                    raise ValueError("Expected one bullet per Bang entry")
                return checks, shots[0] if shots else -1, tick
            frame = self.move["frames"][record]
            if self.move["tick"] or (self.bullet and frame["variants"]):
                raise ValueError("Unexpected follow-up override")
            if record >= self.previous and any(s["child"] == 22 for s in frame["spawns"]):
                shots.append(tick)
            self.run_record(record)
            immediate = bool(self.slot(0x3A))
            # 0049a7f0 calls 004985c0 with a null input when slot 3a is
            # set. The next command scan sees the same history and tick.
            tick += int(not immediate)
            checks.append((tick, int(self.slot(0xA8)), immediate))
        raise ValueError("Unexpected follow-up loop")

    def sample(self, tick, press, hold):
        taps = bytearray(self.neutral * 64)
        previous = False
        for i in range(tick + 1):
            down = i == 0 or i == press or (hold and i > press)
            value = (3 if previous else 0) if down else (1 if previous else 4)
            j = (63 - tick + i) * 28 + 3
            if self.move["name"].startswith("c."):
                taps[j - 3] = 2
            taps[j + self.button] = taps[j + (7 if self.button < 3 else 6)] = value
            previous = down
        self.native.cpu.mem_write(self.inputs, bytes(taps))

    def eligible(self, tick, immediate, press, hold, registers=None):
        from unicorn.x86_const import (UC_X86_REG_ESP, UC_X86_REG_EBP, UC_X86_REG_EDI,
                                       UC_X86_REG_ESI, UC_X86_REG_EIP)
        native = self.native
        if registers is None:
            # The Bang and heavy normal callers have already checked A8 on this record.
            self.set(0xA8, 1)
        else:
            native.cpu.mem_write(self.actor + 4 * 0xA8, registers)
        self.set(0x3A, int(immediate))
        self.sample(tick, press, hold)
        native.put(self.flags, "I", 0)
        native.put(self.actor + 0x366, "B", 0)
        for start, end in ((0x49876D, 0x498AB1), (0x499EF5, 0x499FA1)):
            native.cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x800)
            native.cpu.reg_write(UC_X86_REG_EBP, native.stack)
            native.cpu.reg_write(UC_X86_REG_EDI, self.actor)
            native.cpu.emu_start(start, end, count=50000)
            if native.cpu.reg_read(UC_X86_REG_EIP) != end:
                raise RuntimeError("Follow-up command scan did not finish")
        choice = native.cpu.reg_read(UC_X86_REG_ESI)
        if choice == 0xFFFFFFFF:
            return False
        if choice >= len(self.commands):
            raise RuntimeError("Unexpected follow-up transition index")
        return True


class Repeat(Followup):
    def __init__(self, native, fighter, name, source, facing, button, hunger):
        self.name = name
        super().__init__(native, fighter, source, facing, button, source + 1)
        self.set(0x68, hunger)
        self.set(0x63, 0)
        self.set(0x25, 0)
        self.set(0x7F, 0)
        self.native.put(self.actor + 0x2C4, "I", 0)
        # Whiffs and released starters. Retain variants that affect duration.
        self.move = dict(self.move, tick=self.move["tick"] if name == "marie" else None, frames=[
            dict(frame, variants=[v for v in frame["variants"] if v.get("duration") is not None])
            for frame in self.move["frames"]])

    def apply(self, script):
        # The attack window and Hunger-dependent timings use these writes.
        fields = (0x3A, 0xA8, 0xA9, 0xAA, 0xAB, 0xAC, 0xAD, 0xAE)
        selected = [e for e in script if (e[4][0] == 1 and e[4][1] in fields) or e[4] == [32, 0]]
        AirRecords.apply(self, selected)

    def schedule(self, age):
        scans = []
        tick = 0
        for _ in range(250):
            record = self.clock()
            if record >= len(self.move["frames"]) or tick >= 62:
                return scans
            if self.name == "marie":
                self.sample(tick, age, False)
            self.run_record(record)
            immediate = bool(self.slot(0x3A))
            tick += int(not immediate)
            # Save slots A8..B0 and the flag word at +2c4 until the
            # original command scan that follows this exact record.
            registers = bytes(self.native.cpu.mem_read(self.actor + 4 * 0xA8, 40))
            scans.append((tick, immediate, registers))
        raise RuntimeError("Unexpected repeat loop")

    def decide(self, scans, age):
        follow = opened = closed = -1
        for tick, immediate, registers in scans:
            if self.name == "annie":
                active = struct.unpack_from("<f", registers, 12)[0] > 0
            else:
                active = registers[36] & 1
            if active and opened < 0:
                opened = tick
            if not active and opened >= 0:
                closed = tick
                break
            if active and tick >= age and self.eligible(tick, immediate, age, False, registers):
                follow = tick
                break
        return follow, opened if follow != opened else -1, closed


def compare_bang(lines, load, cpu, entity, failures):
    rows = {}
    for line in lines:
        tag, *values = line.split()
        if tag != "B" or len(values) != 17:
            raise ValueError("Bad Bang trace")
        key = tuple(map(int, values[:6]))
        if key in rows:
            raise ValueError(f"Duplicate Bang trial {key}")
        rows[key] = tuple(map(int, values[6:15]))
    if set(rows) != set(product(range(2), range(2), range(3), range(2), range(2), range(53))):
        raise ValueError("Incomplete Bang trials")

    native = OriginalFloor(cpu, entity, entity + 0x1F000, 64)
    fighter = load("peacock")
    clips = [Followup(native, fighter, n, 1).timeline() for n in (167, 168, 169)]
    # The first command starts on tick 0. Trials of the third shot have
    # a known second press at 30, inside the first command window.
    accepted = errors = 0
    for which, facing in product(range(2), repeat=2):
        actor = Followup(native, fighter, 167 + which, facing)
        checks, _, duration = clips[which]
        start = 30 * which
        opened = start + next(t for t, flag, _ in checks if flag)
        closed = start + next(t for t, flag, _ in checks if not flag and start + t > opened)
        for hold, press in product(range(2), range(53)):
            follow = next((start + t for t, flag, immediate in checks if flag and t >= press
                           and actor.eligible(t, immediate, press, hold)), -1)
            if not which and press == 30 and follow != 30:
                raise ValueError("Unexpected Fire2 setup")
            entries = [0, 30 if which else follow, follow if which else -1]
            shots = [t + clips[i][1] if t >= 0 else -1 for i, t in enumerate(entries)]
            expected = (*entries, *shots, start + duration if follow < 0 else -1,
                        -1 if follow == opened else opened, closed if follow < 0 else -1)
            for side, defense in product(range(2), range(3)):
                key = side, facing, defense, which, hold, press
                accepted += int(follow >= 0)
                if rows[key] != expected:
                    errors += 1
                    if len(failures) < 12:
                        failures.append(dict(bang=key, original=expected, actual=rows[key]))
    return dict(trials=len(rows), accepted=accepted, errors=errors)


def compare_normals(lines, load, cpu, entity, failures):
    rows = {}
    for line in lines:
        tag, name, *values = line.split()
        if tag != "N" or len(values) != 9:
            raise ValueError("Bad repeated normal trace")
        key = name, *map(int, values[:4])
        if key in rows:
            raise ValueError(f"Duplicate repeated normal {key}")
        rows[key] = tuple(map(int, values[4:]))
    native = OriginalFloor(cpu, entity, entity + 0x1F000, 64)
    accepted = errors = 0
    for name in ("parasoul", "painwheel"):
        fighter = load(name)
        button = 2 if name == "parasoul" else 5
        entries = [(122, 123, 0)] if button == 2 else [(120, 122, 0), (122, 123, 24), (123, 124, 36)]
        for depth, (source, target, start) in enumerate(entries):
            for facing in (0, 1):
                actor = Followup(native, fighter, source, facing, button, target)
                checks, _, duration = actor.timeline()
                opened = next(t for t, value, _ in checks if value == 1)
                closed = next(t for t, value, _ in checks if t > opened and value != 1)
                for age in range(52):
                    follow = next((t for t, value, immediate in checks if value == 1 and t >= age
                                   and actor.eligible(t, immediate, age, False)), -1)
                    if name == "painwheel" and depth < 2 and age == entries[depth + 1][2] - start and follow != age:
                        raise ValueError("Bad setup timing")
                    expected = (start, start + follow if follow >= 0 else -1,
                                start + (duration if follow < 0 else follow),
                                -1 if follow == opened else start + opened, start + closed if follow < 0 else -1)
                    for side in (0, 1):
                        key = name, side, facing, depth, age
                        accepted += int(follow >= 0)
                        if rows[key] != expected:
                            errors += 1
                            if len(failures) < 12:
                                failures.append(dict(normal=key, original=expected, actual=rows[key]))
    if len(rows) != 832:
        raise ValueError("Incomplete repeated normal traces")
    return dict(trials=len(rows), accepted=accepted, errors=errors)


def compare_repeats(lines, load, cpu, entity, failures):
    rows = {}
    for line in lines:
        tag, name, *values = line.split()
        if tag != "F" or len(values) != 10:
            raise ValueError("Bad repeat trace")
        key = name, *map(int, values[:4])
        if key in rows:
            raise ValueError(f"Duplicate button repeat {key}")
        rows[key] = tuple(map(int, values[4:]))
    routes = {"valentine": [(132, 5, 0), (133, 5, 23), (136, 3, 0)],
              "eliza": [(130, 2, 0), (131, 2, 26), (133, 5, 0)],
              "annie": [(128, 2, 0)], "umbrella": [(132, 1, 0)], "marie": [(118, 0, 0)]}
    native = OriginalFloor(cpu, entity, entity + 0x1F000, 64)
    errors = accepted = 0
    for name, moves in routes.items():
        fighter = load(name)
        levels = [1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4] if name == "umbrella" else [0]
        for source, button, start in moves:
            for facing in (0, 1):
                for level, hunger in enumerate(levels):
                    schedule = None
                    for age in range(51):
                        # Marie can latch a second LP before the standard
                        # buffer. Replay her per-tick predicate for each age.
                        if schedule is None or name == "marie":
                            actor = Repeat(native, fighter, name, source, facing, button, hunger)
                            schedule = actor.schedule(age)
                        follow, opened, closed = actor.decide(schedule, age)
                        exit_tick = schedule[-1][0] if follow < 0 else follow
                        move = fighter["moves"][source]["successor"] if follow < 0 else source + 1
                        if name == "umbrella" and follow >= 0:
                            branch = fighter["moves"][133]
                            move = next((link["target"] for link in branch["transitions"]
                                         if actor.matches(link["condition"])), branch["successor"])
                        key = name, source, level, facing, age
                        expected = (hunger, start, start + exit_tick, move,
                                    opened + start if opened >= 0 else -1, closed + start if closed >= 0 else -1)
                        accepted += int(follow >= 0)
                        if rows[key] != expected:
                            errors += 1
                            if len(failures) < 12:
                                failures.append(dict(repeat=key, original=expected, actual=rows[key]))
    if len(rows) != 1938:
        raise ValueError("Incomplete follow-up timings")
    return dict(trials=len(rows), accepted=accepted, errors=errors)


def compare_followups(path, load, cpu, entity, failures):
    trials = {"N": [], "B": [], "F": []}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        trials[line.split()[0]].append(line)
    return {"bang": compare_bang(trials["B"], load, cpu, entity, failures),
            "repeats": compare_repeats(trials["F"], load, cpu, entity, failures),
            "normals": compare_normals(trials["N"], load, cpu, entity, failures)}
