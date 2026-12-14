"""Replay set tear transitions from observed owner poses and friendly contacts."""

from itertools import product

from original_floor import AirRecords, bits, number
from original_flights import set_categories


class SetTear(AirRecords):
    def __init__(self, native, definition, side, right, values):
        move, record, ticks, pose, x, y, life, timer, ordinal, threshold = map(int, values)
        super().__init__(native, definition, right, 0, x, y, 0, 0)
        self.enter(move)
        self.previous, self.pose = record, pose
        duration = self.move["frames"][record - 1]["ticks"]
        native.put(self.actor + 0x3A4, "iii", record - 1, ticks + 1, duration)
        self.owner = self.actor + 0x2000
        self.source = native.entity + 0x7000
        native.cpu.mem_write(self.source, bytes(0x500))
        native.put(self.actor + 0x2D4, "I", self.owner)
        native.put(self.actor + 0x2E0, "I", self.source)
        set_categories(native, self.owner, [])
        native.put(self.owner + 0x40 * 4, "f", 15500)
        native.put(self.owner + 0x38 * 4, "f", self.sign)
        native.put(self.source + 0x19 * 4, "f", side + 1)
        for i, v in ((0x19, side + 1), (0xAE, life), (0x80, timer), (0x86, ordinal),
                     (0x7C, threshold), (5, int(y <= 0)), (6, 0)):
            self.set(i, v)
        self.hit = 0
        self.quake = self.flame = False

    def run_record(self, record):
        super().run_record(record)
        frame = self.move["frames"][record]
        for part in [frame, *frame["variants"]]:
            if part.get("hit") and (part is frame or self.matches(part["condition"])):
                self.hit = part["hit"]["damage"]

    def advance_tear(self, x, y, quake):
        n = self.native
        n.put(self.owner + 0x280, "ff", x, y)
        if self.quake != quake:
            self.dispatch([[1, False, [0, bits(quake)], [0, 0], [0x28, bits(17)]]])
            self.quake = quake
        for _ in range(32):
            for link in self.move["transitions"]:
                if link["target"] != self.current and self.matches(link["condition"]):
                    self.enter(link["target"])
                    break
            record = self.clock()
            if record >= len(self.move["frames"]):
                self.enter(self.move["successor"])
                record = self.clock()
            self.run_record(record)
            self.set(6, 0)
            if not self.slot(0x3A):
                break
        else:
            raise ValueError("Set tear did not leave an immediate record")
        remaining = n.get(self.actor - n.entity + 0x3A8, "i")[0]
        return [self.current, record + 1, remaining - 1, self.pose, self.slot(0xAE), self.slot(0xA8),
                self.slot(0xA4), self.hit]

    def receive(self, incoming, tag, flame):
        self.set(6, incoming)
        if incoming:
            self.native.put(self.source + 0x2F * 4, "I", tag)
            if self.flame != flame:
                self.dispatch([[1, False, [0, bits(flame)], [0, 0], [0xA0, bits(10)]]])
                self.flame = flame


def compare_ignition(native, path, load, failures):
    definition = load("parasoul")["children"][34]
    buttons = (16, 32, 64, 128, 256, 512, 20, 36, 68, 132, 260, 516, 1, 2, 3, 4)
    remaining = {(side, facing, setup, button) for side, facing, setup in product(range(2), range(2), range(3))
                 for button in ((16, 2, 4) if setup == 2 else buttons)}
    setups, traces = [], []
    cases = samples = errors = explosions = tears = chains = 0
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        tag, *fields = line.split()
        if tag == "S":
            identity = tuple(map(int, fields[:4]))
            if not setups:
                key = side, right, setup, button = identity
                remaining.remove(key)
                native.set_floor(145 if side else 64)
                cases += 1
            if identity != key or int(fields[4]) != len(setups):
                raise ValueError(f"Invalid set tear at {identity}")
            setups.append(fields[5:])
            traces.append([])
        elif tag == "I" and setups:
            traces[int(fields[0])].append(fields[1:])
        elif tag == "Z" and setups:
            if len(setups) != 1 + (setup == 2):
                raise ValueError(f"Wrong number of set tears at {key}")
            for i, (initial, rows) in enumerate(zip(setups, traces)):
                actor = SetTear(native, definition, side, right, initial)
                tears += 1
                tick, damage = map(int, fields[i * 2:i * 2 + 2])
                if len(rows) != (tick + 1 if tick >= 0 else 90):
                    raise ValueError(f"Missing set tear samples at {key}, {i}")
                for t, row in enumerate(rows):
                    step, x, y, quake, incoming, source, flame, *actual = row
                    if int(step) != t:
                        raise ValueError(f"Invalid tear clock at {key}, {t}")
                    actual = [number(bits(float(v))) for v in actual]
                    original = actor.advance_tear(number(bits(float(x))), number(bits(float(y))), int(quake))
                    if original != actual:
                        errors += 1
                        if len(failures) < 20:
                            failures.append(dict(ignition=[*key, i, t], actual=actual, original=original))
                    samples += 1
                    if int(incoming) and int(source) == 0x7DD9D702 and actor.current in (2, 9):
                        chains += 1
                    actor.receive(int(incoming), int(source), int(flame))
                explosions += int(damage > 0)
            setups.clear()
            traces.clear()
        else:
            raise ValueError(f"Invalid tear row {line}")
    if remaining or setups or not samples:
        raise ValueError("Incomplete set tear traces")
    return dict(cases=cases, tears=tears, samples=samples, explosions=explosions, chains=chains, errors=errors)
