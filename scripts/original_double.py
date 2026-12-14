"""Check hit-script displacements and Double's morph and five-bar mode records."""

from itertools import product
import struct

from original_floor import AirRecords, bits, number


def displacement(body, x, y):
    """Run the position part of 004984b0 before super-freeze bookkeeping."""
    from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
    native = body.native
    native.put(body.actor + 0x2F4, "ff", x, y)
    native.put(body.actor + 0x328, "ff", 0, 0)
    native.cpu.reg_write(UC_X86_REG_ECX, body.actor)
    native.cpu.reg_write(UC_X86_REG_ESP, native.stack)
    native.run(0x4984B0, 0x498566)
    return struct.unpack("<ff", native.cpu.mem_read(body.actor + 0x328, 8))


def affected(fighter):
    for index, move in enumerate(fighter["moves"]):
        for record, frame in enumerate(move["frames"]):
            for v, part in enumerate([frame, *frame["variants"]]):
                hit = part.get("hit")
                if hit and any(not e[1] and e[4][0] == 1 and e[4][1] in (0xA0, 0xA1)
                               for script in hit["scripts"][:2] for e in script):
                    yield (index, record, v), hit


def position(native, fighter, hit, sign, case, ax, ay, x, y):
    air = y > 0
    body = AirRecords(native, fighter, sign < 0, 0, x, y + native.floor, 0, 9 if air else 0)
    source = body.actor + 0x2000
    initial = fighter["initial"]
    native.put(source, f"{len(initial)}f", *initial)
    native.put(body.actor + 0x2E0, "I", source)
    native.put(source + 0x2E8, "I", body.actor + 0x1000)
    for slot, value in ((0x38, sign), (0x40, 14300), (0x1B, 1), (0xA0, ax),
                        (0xA1, ay + native.floor), (0xA8, case % 2)):
        native.put(source + 4 * slot, "f", value)
    for slot, value in ((5, not air), (6, 1), (7, 0), (0x1B, 1), (0x34, hit["stop"]),
                        (0x35, hit["stun"]), (0x3B, 2 if air else 3), (0x5D, 0)):
        body.set(slot, value)
    body.apply(hit["scripts"][0 if air else 1])
    dx, dy = displacement(body, x, y + native.floor)
    return [x + dx, max(0, y + dy), -body.slot(0x9E), body.slot(0x9F),
            int(body.slot(0x34)), int(body.slot(0x35))]


def compare_positions(native, rows, names, load, failures):
    remaining = set()
    hits = {}
    for name in names:
        for key, hit in affected(load(name)):
            hits[(name, *key)] = hit
            remaining.update((name, *key, sign, case) for sign, case in product((-1, 1), range(5)))
    errors = 0
    for row in rows:
        _, name, *items = row
        index, record, v, sign, case = map(int, items[:5])
        params = list(map(float, items[5:]))
        key = name, index, record, v, sign, case
        remaining.remove(key)
        expected = position(native, load(name), hits[key[:4]], sign, case, *params[:4])
        if [number(bits(n)) for n in params[4:]] != expected:
            errors += 1
            if len(failures) < 32:
                failures.append(dict(position=key, original=expected, actual=params[4:]))
    if remaining or not hits:
        raise ValueError(f"Missing position tests for {len(remaining)} cases")
    return dict(positions=len(rows), descriptors=len(hits), fighters=len({k[0] for k in hits}), errors=errors)


class Legion(AirRecords):
    def __init__(self, native, fighter, right):
        super().__init__(native, fighter, right, 0, 0, 0, 0, 0)
        for slot, value in ((0x05, 1), (0x85, 1), (0x1B, 1), (0x42, 300)):
            self.set(slot, value)
        history = bytearray(self.neutral * 64)
        for i, direction in enumerate((2, 3, 4), 61):
            history[i * 28] = direction if right else 4 - direction
        for i in (3, 4, 10, 12):
            history[63 * 28 + i] = 0
        native.cpu.mem_write(self.inputs, bytes(history))
        links = fighter["moves"][21]["transitions"]
        if not any(self.matches(l["condition"]) for l in links if l["target"] == 189):
            raise ValueError("Original command rejected")
        self.other = self.actor + 0x2000
        self.enter(189)

    def enter(self, index):
        super().enter(index)
        for i in (1, 2, 3):
            self.set(i, 0)
        for i in (0xA4, 0xA5):
            self.set(i, 1)

    def apply(self, script):
        self.dispatch([e for e in script if e[4][0] in (1, 0x11, 0x19, 0x20)])

    def advance(self, x, y, target):
        native = self.native
        self.set(5, int(y <= 0 and self.slot(0x9F) <= 0))
        if target:
            native.put(self.actor + 0x2E0, "I", self.other)
            for i, value in zip((0x36, 0x38, 0x40, 0x9E, 0x9F, 0xA0, 0xA1), target, strict=True):
                native.put(self.other + 4 * i, "f", value + (native.floor if i == 0xA1 else 0))
        world_y = number(bits(y + native.floor))
        dx = dy = 0.
        for _ in range(64):
            record = self.clock()
            if record >= len(self.move["frames"]):
                self.enter(self.move["successor"])
                continue
            self.set(0xA0, x)
            self.set(0xA1, world_y)
            self.run_record(record)
            step_x, step_y = displacement(self, x, world_y)
            dx = number(bits(dx + step_x))
            dy = number(bits(dy + step_y))
            if not self.slot(0x3A):
                break
            for link in self.move["transitions"]:
                if 191 <= link["target"] <= 217 and self.matches(link["condition"]):
                    self.enter(link["target"])
                    break
        else:
            raise ValueError("Morph record loop did not terminate")
        remaining = struct.unpack("<i", native.cpu.mem_read(self.actor + 0x3A8, 4))[0]
        _, _, vx, vy, _ = native.step(x, y, self.slot(0x9E), self.slot(0x9F), self.slot(0x8E),
                                      self.slot(5), self.slot(0x36), self.slot(0x37),
                                      self.slot(0x3B), self.slot(0x38), (dx, dy))
        self.set(0x9E, vx)
        self.set(0x9F, vy)
        return [self.current, record + 1, max(remaining - 1, 0), self.pose, self.slot(0x38),
                vx, vy, number(bits(x + dx)), number(bits(number(bits(world_y + dy)) - native.floor)), self.slot(0xA4), self.slot(0xA8)]


def compare_legion(native, path, roster, load, failures):
    native.set_floor(64)
    rows = [line.split() for line in path.read_text(encoding="utf-8-sig").splitlines()]
    names = {row["name"] for row in roster}
    report = compare_positions(native, [r for r in rows if r[0] == "P"], names, load, failures)
    remaining = set(product(names, (0, 1), (0, 1), range(5)))
    key = None
    samples = teleports = finishes = guarded = misses = 0
    for row in rows:
        if row[0] == "P":
            continue
        if row[0] == "C":
            if key is not None:
                raise ValueError("Unfinished morph trial")
            key = row[1], *map(int, row[2:])
            remaining.remove(key)
            name, side, right, setup = key
            actor = Legion(native, load("double"), right) if name == "parasoul" and not side else None
            debit = None
            continue
        if row[0] == "F":
            last, damage, first, recovered, free, delay, paid, forms, hit, block = map(int, row[1:11])
            if actor and paid != debit:
                raise ValueError(f"Unexpected meter timing for {key}")
            if (free < recovered or recovered < 0 or (setup in (0, 1) and last != 217)
                    or hit + block + (first < 0) != 1 or (last == 217) != bool(hit)):
                raise ValueError(f"Incomplete morph for {key}")
            key = None
            finishes += last == 217
            guarded += block
            misses += first < 0
            continue
        if row[0] != "T" or actor is None:
            raise ValueError(f"Unexpected morph sample {row[0]}")
        tick = int(row[1])
        x, y, move, record, ticks, pose, hit, block, *values = (number(bits(float(s))) for s in row[2:])
        actual = [move, record, ticks, pose, *values[:7]]
        expected = actor.advance(x, y, values[7:])
        if debit is None and actor.slot(0x42) == 0:
            debit = tick
        if actual != expected:
            report["errors"] += 1
            if len(failures) < 32:
                failures.append(dict(trial=key, tick=tick, actual=actual, original=expected))
        actor.set(1, hit)
        actor.set(2, block)
        actor.set(3, hit + block)
        samples += 1
        teleports += 192 <= expected[0] <= 216 and expected[0] % 2 == 0
    if key is not None or remaining or not samples:
        raise ValueError("Missing Nightmare Legion coverage")
    return dict(**report, trials=finishes+guarded+misses, finishes=finishes, guarded=guarded,
                misses=misses, samples=samples, teleports=teleports)


class Moai(AirRecords):
    """Run activation, mode controls, individual timers and exit through the original records."""

    def __init__(self, native, fighter, right, scenario):
        super().__init__(native, fighter, right, 0, 0, 0, 0, 0)
        self.history_data = bytearray(self.neutral * 64)
        self.history_data[61 * 28] = 2
        for i, value in ((0x05, scenario != 1), (0x85, 1), (0x1B, 1), (0x1E, 0),
                         (0x40, 1000 if scenario == 5 else 15500), (0x42, 400 if scenario == 4 else 500)):
            self.set(i, value)
        self.inputs_for(4 | 24 << 4, shift=False)
        source = 98 if scenario == 1 else 21
        target = next((link["target"] for link in fighter["moves"][source]["transitions"]
                       if link["target"] in (218, 219) and self.matches(link["condition"])), None)
        if target != (None if scenario == 4 else 219 if scenario == 1 else 218):
            raise ValueError("Unexpected Moai entry")
        self.exited = False
        self.to_emit = {}
        self.shots = []
        for move in fighter["moves"][218:230]:
            frames = move["frames"] + ([move["tick"]["frame"]] if move.get("tick") else [])
            for frame in frames:
                for part in [frame, *frame["variants"]]:
                    if part["spawns"]:
                        self.to_emit[id(part["script"])] = [s for s in part["spawns"] if 74 <= s["child"] <= 77]
        if target is not None:
            self.enter(target)

    def inputs_for(self, keys, shift=True):
        # Each test shot uses a fresh one-tick press. The input command
        # evaluator needs the grouped punch and kick edges as well.
        if shift:
            self.history_data[:-28] = self.history_data[28:]
        sample = bytearray(self.neutral)
        sample[0] = {0: 8, 1: 4, 2: 0, 4: 2, 5: 3, 6: 1}[keys & 15]
        buttons = keys >> 4
        for offset in range(6):
            if buttons & (1 << offset):
                sample[3 + offset] = 0
        if buttons & 7:
            sample[10] = 0
        if buttons & 56:
            sample[9] = 0
        if buttons == 24:
            sample[11] = 0
        self.history_data[-28:] = sample
        self.native.cpu.mem_write(self.inputs, bytes(self.history_data))

    def enter(self, index):
        super().enter(index)
        for slot in (0xA4, 0xA5):
            self.set(slot, 1)

    def apply(self, script):
        for shot in self.to_emit.get(id(script), ()):
            self.shots.append((self.time, shot))
        self.dispatch([e for e in script if e[4][0] in (1, 0x11, 0x19, 0x20)])

    def advance(self, tick, keys, height):
        self.time = tick
        if tick:
            self.inputs_for(keys)
        self.set(5, int(height <= 0 and self.slot(0x9F) <= 0))
        for _ in range(64):
            for link in self.move["transitions"]:
                if 220 <= link["target"] <= 228 and self.matches(link["condition"], buffered=True):
                    self.enter(link["target"])
                    break
            record = self.clock()
            if record >= len(self.move["frames"]):
                self.enter(self.move["successor"])
                if self.current == 21:
                    return None
                continue
            self.run_record(record)
            if not self.slot(0x3A):
                break
        else:
            raise ValueError("Nonterminating Moai record")
        if self.current == 228 and not self.exited:
            self.exited = True
            # The persistent transformation controller clears team meter
            # on leaving the Moai category and emits the five pieces.
            exit_record = self.fighter["children"][55]["moves"][0]["frames"][1]
            variant = next(v for v in exit_record["variants"] if any(s["child"] == 78 for s in v["spawns"]))
            self.apply(variant["script"])
        _, y, vx, vy, _ = self.native.step(1875, height, self.slot(0x9E), self.slot(0x9F), 0,
                                          self.slot(5), self.slot(0x36), self.slot(0x37),
                                          self.slot(0x3B), self.slot(0x38))
        self.set(0x9E, vx)
        self.set(0x9F, vy)
        remaining = struct.unpack("<i", self.native.cpu.mem_read(self.actor + 0x3A8, 4))[0]
        return [self.current, record + 1, max(remaining - 1, 0), self.pose, self.slot(0x42),
                self.slot(0xA4), self.slot(0xA8), self.slot(0xAA), self.slot(0xAB),
                self.slot(0xAC), y, vy, self.slot(0x40)]


def first_shot(native, fighter, right, spawn, data):
    ax, ay, left, edge, top, bottom = data
    x = int(ax) + (1 if right else -1) * spawn["x"]
    y = int(ay + native.floor) - spawn["y"]
    shot = AirRecords(native, fighter["children"][spawn["child"]], right, 0, x, y, 0, 0)
    for slot, value in ((15, left), (16, edge), (17, top + native.floor), (18, bottom + native.floor)):
        shot.set(slot, value)
    shot.apply(spawn["script"])
    shot.enter(0)
    dx = dy = 0.
    for _ in range(8):
        record = shot.clock()
        if record >= len(shot.move["frames"]):
            shot.enter(shot.move["successor"])
            continue
        shot.set(0xA0, x)
        shot.set(0xA1, y)
        shot.run_record(record)
        sx, sy = displacement(shot, x, y)
        dx, dy = number(bits(dx + sx)), number(bits(dy + sy))
        if not shot.slot(0x3A):
            break
    else:
        raise ValueError("Missing active Moai projectile record")
    result = native.step(x, y - native.floor, shot.slot(0x9E), shot.slot(0x9F), shot.slot(0x8E), 0,
                         shot.slot(0x36), shot.slot(0x37), shot.slot(0x3B), shot.slot(0x38), (dx, dy))
    hit = shot.fighter["moves"][0]["frames"][0]["variants"][0]["hit"]
    return [*result[:4], hit["damage"]]


def compare_moai(native, path, load, failures):
    native.set_floor(64)
    fighter = load("double")
    remaining = set(product((0, 1), range(6)))
    errors = samples = shots = 0
    actor = None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        record, *fields = line.split()
        if record == "M":
            if actor:
                raise ValueError("Unfinished Moai sequence")
            right, scenario = map(int, fields)
            remaining.remove((right, scenario))
            actor = Moai(native, fighter, right, scenario)
            observed = []
            ended = None
        elif record == "A":
            tick, keys = map(int, fields[:2])
            height, *actual = (number(bits(float(s))) for s in fields[2:])
            original = actor.advance(tick, keys, height)
            if original is None:
                ended = tick
                if actual[0] != 21:
                    raise ValueError("Missing return from Moai")
                continue
            samples += 1
            if actual != original:
                errors += 1
                if len(failures) < 32:
                    failures.append(dict(moai=[right, scenario, tick], actual=actual, original=original))
        elif record == "B":
            observed.append([number(bits(float(v))) for v in fields])
        elif record == "Z":
            if int(fields[1]) != (-1 if scenario == 4 else ended):
                raise ValueError("Moai recovery tick changed")
            for (tick, spawn), data in zip(actor.shots, observed, strict=True):
                shots += 1
                original = [tick, spawn["child"], *first_shot(native, fighter, right, spawn, data[2:8])]
                actual = data[:2] + data[8:]
                if actual != original:
                    errors += 1
                    if len(failures) < 32:
                        failures.append(dict(shot=[right, scenario, tick], actual=actual, original=original))
            actor = None
        else:
            raise ValueError(f"Unknown Moai record {record}")
    if remaining or actor or not samples or not shots:
        raise ValueError("Missing Moai trials")
    return dict(samples=samples, projectiles=shots, errors=errors)
