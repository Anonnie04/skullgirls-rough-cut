"""Check Gregor's wall launch, turn, impact and release on the original engine."""

from itertools import product
import struct

from original_armor import apply_hit
from original_flights import set_categories
from original_floor import AirRecords, bits, number


class Wall(AirRecords):
    def __init__(self, native, victim, attacker, right, width):
        from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_EDI, UC_X86_REG_XMM2
        super().__init__(native, victim, not right, 0, 0, 0, 0, 0)
        source = self.actor + 0x2000
        initial = attacker["initial"]
        native.put(source, f"{len(initial)}f", *initial)
        native.put(source + 0x2D8, "I", self.actor)
        native.put(source + 0x38 * 4, "f", -self.sign)
        native.put(source + 0x1B * 4, "f", 1)
        native.put(self.actor + 0x2E0, "I", source)
        # A successful unblocked hit sets bit 0 and clears bit 1. The
        # original publishes slots 6 and 7 before processing s.Hit.
        native.put(native.stack + 8, "I", self.actor)
        native.put(native.stack - 0x90, "I", self.code)
        native.put(self.actor + 0x366, "B", 3)
        native.cpu.reg_write(UC_X86_REG_EBP, native.stack)
        native.run(0x4A0353, 0x4A038B)
        native.cpu.reg_write(UC_X86_REG_EDI, self.actor)
        native.cpu.reg_write(UC_X86_REG_XMM2, bits(1.0))
        native.run(0x49821F, 0x49824A)
        hit = attacker["moves"][173]["frames"][0]["hit"]
        for slot, value in {5: 1, 0x1B: 1, 0x34: hit["stop"], 0x35: hit["stun"], 0x40: 15500,
                            0x41: 15500, 0x46: 0, 0x53: 1, 0x54: hit["damage"],
                            0x59: hit["meter"], 0x5C: hit["meter"]}.items():
            self.set(slot, value)
        apply_hit(self, victim, hit["scripts"][1])
        self.response = [self.slot(0x38) * self.slot(0x9E), self.slot(0x9F), self.slot(0x34),
                         self.slot(0x35), self.slot(0x5D)]
        self.set(6, 0)
        self.set(0x34, 0)
        self.set(0xA2, 1)
        self.set(0xA3, 1)
        self.camera = native.entity + 0x4000
        native.put(0xC5EA4C, "I", self.camera)
        native.put(native.entity + 0x6010, "i", width)
        self.enter(305)

    def enter(self, index):
        super().enter(index)
        set_categories(self.native, self.actor, self.move["categories"])
        self.native.put(self.actor + 0x760, "4i", *self.fighter["camera_bounds"])

    def apply(self, expressions):
        facing = self.slot(0x38)
        super().apply(expressions)
        if facing != self.slot(0x38):
            self.set(0x9E, -self.slot(0x9E))

    def advance_wall(self, low, high, x, y):
        from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_EBP
        native = self.native
        native.put(self.camera + 0x25C, "4i", 940, 64, low, high)
        native.put(self.actor + 0x2F4, "ffii", x, y + 64, int(x), int(y + 64))
        native.cpu.reg_write(UC_X86_REG_ESI, self.actor)
        native.cpu.reg_write(UC_X86_REG_EBP, native.stack)
        native.cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x400)
        native.run(0x49BC5C, 0x49BF24)
        edge = self.slot(0x0D)
        self.set(5, int(y <= 0))
        self.set(0xA0, x)
        self.set(0xA1, y + 64)
        for _ in range(32):
            if self.current == 307:
                for link in self.move["transitions"]:
                    if link["target"] == 308 and self.matches(link["condition"]):
                        self.enter(308)
                        break
            record = self.clock()
            if record >= len(self.move["frames"]):
                self.enter(self.move["successor"])
                record = self.clock()
            self.run_record(record)
            if not self.slot(0x3A):
                break
        else:
            raise ValueError("Nonterminating wall record")
        facing, mode = self.slot(0x38), self.slot(0x3B)
        dx = facing * (self.slot(0xA0) - x)
        dy = self.slot(0xA1) - number(bits(y + 64))
        gravity = self.slot(0x36)
        xx, yy, vx, vy, _ = native.step(x, y, self.slot(0x9E), self.slot(0x9F), 0, y <= 0,
                                       gravity, self.slot(0x37), mode, facing, (dx, dy),
                                       bounds=self.fighter["camera_bounds"])
        self.set(0x9E, vx)
        self.set(0x9F, vy)
        ticks = struct.unpack("<i", native.cpu.mem_read(self.actor + 0x3A8, 4))[0] - 1
        return [self.current, record + 1, ticks, facing, edge, xx, yy, vx, vy, gravity, mode]


def compare_wall(native, path, load, failures):
    native.set_floor(64)
    cases = samples = horizontal = turns = impacts = errors = links = 0
    remaining = set(product(range(2), range(2), (1700, 3750),
                            ((180, 0), (850, 0), (850, 18), (850, 19), (850, 20), (850, 21))))
    actor = None
    contact = False
    for row in path.read_text(encoding="utf-8-sig").splitlines():
        mark, *data = row.split()
        if mark == "G":
            if actor:
                raise ValueError("Unfinished rebound case")
            side, right, width, gap, delay = map(int, data)
            key = side, right, width, (gap, delay)
            remaining.remove(key)
            actor = Wall(native, load("robofortune"), load("filia"), right, width)
            contact = False
            previous = int(actor.response[2])
            first = None
            cases += 1
        elif mark == "H":
            if not actor or contact:
                raise ValueError("Unexpected wall contact")
            contact = True
            actual = list(map(int, data[3:]))
            if actual != actor.response:
                failures.append(dict(wall=key, actual=actual, expected=actor.response))
                errors += 1
        elif mark == "R":
            tick, low, high = map(int, data[:3])
            x, y, *actual = [number(bits(float(v))) for v in data[3:]]
            if not contact or tick != previous + 1:
                raise ValueError(f"Nonconsecutive wall clock at {key}, {tick}")
            previous = tick
            last = actor.current
            expected = actor.advance_wall(low, high, x, y)
            # The point separation pass may move both bodies after the
            # launch. Compare the clipped horizontal motion after the turn.
            if last == 305 and actor.current == 307:
                turns += 1
            if last == 307 and actor.current == 309:
                impacts += 1
                first = tick
            compare_x = actor.current != 305
            horizontal += int(compare_x)
            if (actual[:5] != expected[:5] or actual[6:] != expected[6:]
                    or (compare_x and actual[5] != expected[5])):
                errors += 1
                if len(failures) < 12:
                    failures.append(dict(wall=key, tick=tick, actual=actual, expected=expected))
            samples += 1
        elif mark == "L":
            fifth, impact, _, _, _, capture, _ = map(int, data)
            if not actor or actor.current != 310 or impact - fifth != first:
                raise ValueError(f"Incomplete wall trajectory at {key}, {first}, {impact-fifth}")
            links += capture
            actor = None
        else:
            raise ValueError(f"Unknown wall event: {mark}")
    if remaining or actor or not (cases == turns == impacts):
        raise ValueError("Incomplete wall motion trace")
    return dict(cases=cases, samples=samples, horizontal=horizontal, turns=turns,
                impacts=impacts, local_links=links, errors=errors)
