"""Trace Parasoul's kick tears through the original record and motion routines."""

from original_floor import AirRecords, bits


def read_trials(path, native, failures):
    trials, offsets = {}, set()
    errors = 0
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        tag, *row = line.split()
        if tag == "S":
            name, right, ox, oy, *fields = row
            right, ox, oy = map(int, (right, ox, oy))
            x, y, sx, sy, px, py = map(float, fields)
            sample = name, right, ox, oy, sx, sy
            if sample in offsets:
                raise ValueError("Duplicate spawn offset")
            offsets.add(sample)
            expected = spawn_at(native, right, dict(x=ox, y=oy), x, y, sx, sy)
            if expected != (px, py):
                errors += 1
                if len(failures) < 20:
                    failures.append(dict(origin=sample, native=expected, actual=(px, py)))
        elif tag == "T":
            key = tuple(map(int, row[:5]))
            if key in trials or len(row) != 9:
                raise ValueError("Invalid Napalm Toss trial")
            actors, tears = [], []
            trials[key] = (tuple(map(float, row[5:])), actors, tears)
        elif tag == "A" and len(row) == 9:
            actors.append(tuple(map(float, row)))
        elif tag == "E" and len(row) == 13:
            tears.append(tuple(map(float, row)))
        else:
            raise ValueError("Invalid Napalm Toss row")
    if set(trials) != {(f, r, a, k, t) for f in (0, 1) for r in (0, 1)
                       for a in (0, 1) for k in range(3) for t in (0, 23, 80)}:
        raise ValueError("Missing Napalm Toss trials")
    if offsets != {(name, r, x, y, sx, sy) for name in ("peacock", "parasoul") for r in (0, 1)
                   for x in (-41, 113) for y in (-177, 53) for sx in (0, .375, 1, 1.75)
                   for sy in (.5, 1, 1.375)}:
        raise ValueError("Missing spawn offsets")
    return trials, len(offsets), errors


class Launcher(AirRecords):
    released = None

    def run_record(self, record):
        frame = self.move["frames"][record]
        super().run_record(record)
        for part in frame["variants"]:
            for spawn in part["spawns"]:
                if spawn["child"] == 33 and self.matches(part["condition"]):
                    if self.released:
                        raise ValueError("Duplicate tear launch")
                    self.released = spawn, self.slot(0xA0), self.slot(0xA1), self.slot(0xA4), self.slot(0xA5)


def spawn_at(native, right, spawn, x, y, sx, sy):
    from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_EDI, UC_X86_REG_ESI, UC_X86_REG_ESP

    # Spawns with an authored offset use two integer operations, even
    # when the owner is between pixels. The new body's origin is zero.
    cpu, child, stack = native.cpu, native.entity, native.stack
    parent = child + 0x4000
    native.put(child + 0x2FC, "ii", 0, 0)
    native.put(parent + 0x2FC, "ii", int(x), int(y + native.floor))
    native.put(parent + 0xE0, "f", 1 if right else -1)
    native.put(parent + 0x290, "ff", sx, sy)
    native.put(stack + 0x10, "ii", spawn["x"], spawn["y"])
    cpu.reg_write(UC_X86_REG_ESI, child)
    cpu.reg_write(UC_X86_REG_EDI, parent)
    cpu.reg_write(UC_X86_REG_EBP, stack)
    cpu.reg_write(UC_X86_REG_ESP, stack - 0x400)
    native.run(0x49A320, 0x49A406)
    px, py = native.get(0x328, "ff")
    return px, py - native.floor

class Tear(AirRecords):
    def run_record(self, record):
        current = bytearray(self.neutral)
        # Keep the actual held, released and idle samples through immediate records.
        key = 3 if self.tick < self.release else 1 if self.tick == self.release else 4
        current[3 + self.button] = current[9] = key
        self.native.cpu.mem_write(self.inputs + 63 * 28, bytes(current))
        self.set(0x96, 0)
        super().run_record(record)

    def apply(self, script):
        # Palette fetches and the owner's cosmetic flag play no role
        # in the trajectory of the unopposed tear.
        super().apply([e for e in script if e[0] != 27 and e[3][0] != 9])

    def outside(self, center):
        from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_ESI, UC_X86_REG_ESP
        native = self.native
        cpu, body, stack = native.cpu, native.entity, native.stack
        definition, camera = body + 0x1000, body + 0x2000
        native.put(0xC5EA4C, "I", camera)
        native.put(body + 0x330, "I", definition)
        native.put(body + 0x2D4, "I", body + 0x3000)
        native.put(body + 0xE0, "f", self.sign)
        native.put(body + 0x2FC, "ii", int(self.slot(0xA0)), int(self.slot(0xA1)))
        native.put(definition + 0x360, "4i", *self.fighter["camera_bounds"])
        # These trials use a 3,750-unit stage and the observed center
        # of the full-zoom gameplay bounds on the preceding tick.
        native.put(camera + 0x25C, "4i", 0, 2000, center - 705, center + 705)
        cpu.reg_write(UC_X86_REG_EBP, stack)
        cpu.reg_write(UC_X86_REG_ESP, stack - 0x400)
        cpu.reg_write(UC_X86_REG_ESI, body)
        native.run(0x49BC5C, 0x49BF24)
        return native.get(0x34, "f")[0]


def compare_tosses(native, path, load, failures):
    native.set_floor(64)
    fighter = load("parasoul")
    child = fighter["children"][33]
    trials, origins, errors = read_trials(path, native, failures)
    samples = movements = landings = edges = 0

    def compare(tag, tick, observed, expected):
        nonlocal errors
        if list(map(bits, expected)) != list(map(bits, observed)):
            errors += 1
            if len(failures) < 20:
                failures.append(dict(toss=key, part=tag, tick=tick, native=expected, actual=observed))

    for key, (start, actors, tears) in trials.items():
        _, right, air, strength, release = key
        x, y, vx, vy = start
        parent = Launcher(native, fighter, right, strength + 3, x, y, vx if right else -vx, vy)
        parent.set(5, 1 - air)
        parent.enter((198 if air else 186) + strength)
        launch = None
        if len(actors) != 37:
            raise ValueError("Incomplete parent trace")
        for tick, row in enumerate(actors):
            x, y, vy, offset, contact = parent.advance(tick)
            parent.set(5, contact)
            expected = (tick, parent.current, parent.previous, parent.pose, x, y, parent.slot(0x9E), vy,
                        parent.slot(0x36))
            compare("parent", tick, row, expected)
            movements += 1
            if parent.released and launch is None:
                launch = tick

        if launch is None or not tears:
            raise ValueError("Missing throw")
        spawn = parent.released[0]
        x, y = spawn_at(native, right, *parent.released)
        tear = Tear(native, child, right, strength + 3, x, y, 0, 0)
        tear.release = release
        tear.enter(0)
        tear.apply(spawn["script"])
        for i, fields in enumerate(tears):
            tick = tear.tick = launch + i
            if i:
                tear.set(0x0D, tear.outside(int(tears[i - 1][-1])))
                for link in tear.move["transitions"]:
                    if link["target"] in (4, 2) and tear.matches(link["condition"]):
                        tear.enter(link["target"])
                        break
            x, y, vy, offset, contact = tear.advance(i)
            tear.set(5, contact)
            if tear.current in (2, 5):
                landings += int(tear.current == 5)
                edges += int(tear.slot(0x0D) != 0)
                settled, = tear.move["frames"][0]["spawns"]
                sx, sy = spawn_at(native, right, settled, x, y, tear.slot(0xA4), tear.slot(0xA5))
                compare("set", tick, fields[:9], (tick, settled["child"], 0, 2, sx, sy, 0, 0, 0))
                samples += 1
                if i + 1 != len(tears):
                    raise ValueError(f"Late set in {key} at {tick}")
                break
            # Slot 0d is an integer exit category. A left-facing zero
            # can carry a negative sign in the original floating slot.
            expected = (tick, 33, tear.current, tear.previous, x, y, tear.slot(0x9E), vy, offset,
                        tear.slot(0x36), tear.slot(0xAF), int(tear.slot(0x0D)))
            compare("tear", tick, fields[:-1], expected)
            samples += 1
        else:
            raise ValueError(f"Early set in {key} at {tick} {expected} {fields}")
    return dict(trials=len(trials), origins=origins, movements=movements, samples=samples, landings=landings,
                edges=edges, errors=errors)
