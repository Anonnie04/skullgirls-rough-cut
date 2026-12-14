"""Check Marie's Dust Bunny toss, ground recovery and jump toward the opponent."""

from itertools import product
from original_floor import AirRecords, bits, number
from original_flights import set_categories
from original_toss import spawn_at


class Bunny(AirRecords):
    def __init__(self, native, fighter, right, strength, x):
        spawn, = [s for f in fighter["moves"][163]["frames"] for s in f["spawns"] if s["child"] == 33]
        x, y = spawn_at(native, right, spawn, x, 0, 1, 1)
        super().__init__(native, fighter["children"][33], right, 0, x, y, 0, 0)
        self.owner = native.entity + 0x7000
        self.target = self.actor + 0x2000
        native.cpu.mem_write(self.owner, bytes(0x500))
        native.put(self.actor + 0x2D4, "I", self.owner)
        native.put(self.actor + 0x2E4, "I", self.owner)
        native.put(self.target + 0x2D8, "I", self.owner)
        native.put(self.owner + 0x2A0, "f", strength)
        # 00491b40 looks up categories by move index, including the
        # previous index in slot 28 on the two different death paths.
        set_categories(native, self.actor, [])
        for i, move in enumerate(self.fighter["moves"]):
            address = native.entity + 0x15000 + i * 128
            tags = address + 64
            values = move["categories"]
            native.put(self.actor + 0x780 + 4 * i, "I", address)
            native.put(address + 0x20, "3I", tags, tags + len(values) * 4, tags + len(values) * 4)
            native.put(tags, f"{len(values)}I", *values)
        self.armed = 0
        self.enter(0)
        self.dispatch(spawn["script"])
        self.fresh = True

    def enter(self, index):
        from unicorn.x86_const import UC_X86_REG_ESI
        self.native.cpu.reg_write(UC_X86_REG_ESI, self.actor)
        self.native.run(0x49CE7D, 0x49CE8D)
        self.set(0x27, index)
        for i in (1, 2, 3):
            self.set(i, 0)
        super().enter(index)

    def matches(self, condition):
        # No captures, owner c.LK, reflection, victory or death on approach.
        if any(test[2][0] in (9, 25, 129) for s in condition["steps"] for test in s["tests"]):
            return False
        return super().matches(condition)

    def apply(self, script):
        # The game picks one of three cosmetic idles. Use the choice the
        # match already made, then let its own clock select the next move.
        # The dynamic tag update only affects the flash after the latch.
        super().apply([e for e in script if e[2][0] != 4 and e[0] != 0x76])
        if self.current == 2 and script is self.move["tick"]["frame"]["script"]:
            self.armed += 1
        if any(e[2][0] == 4 and e[4] == [1, 0x68] for e in script):
            self.set(0x68, self.idle)

    def advance(self, target, idle):
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESI, UC_X86_REG_ESP, UC_X86_REG_XMM4
        n = self.native
        cpu = n.cpu
        self.idle = idle
        x, y, supported = self.slot(0xA0), self.slot(0xA1), self.slot(5)
        n.put(self.actor + 0x328, "ff", 0, 0)
        n.put(self.actor + 0x346, "H", int(supported))
        n.put(self.actor + 0x2F4, "ffii", x, y + n.floor, int(x), int(y + n.floor))
        n.put(self.target + 0x2FC, "i", int(target))
        n.put(self.target + 0x280, "f", target)
        for _ in range(48):
            if not self.fresh:
                for link in self.move["transitions"]:
                    if link["target"] != self.current and self.matches(link["condition"]):
                        self.enter(link["target"])
                        break
            self.fresh = False
            record = self.clock()
            if record >= len(self.move["frames"]):
                self.enter(self.move["successor"])
                record = self.clock()
            if self.current == 14 and self.move["frames"][record]["destroy"]:
                return None
            cpu.reg_write(UC_X86_REG_ECX, self.actor)
            cpu.reg_write(UC_X86_REG_ESP, n.stack)
            n.run(0x4981D0, 0x498331)
            self.run_record(record)
            cpu.reg_write(UC_X86_REG_ECX, self.actor)
            cpu.reg_write(UC_X86_REG_ESP, n.stack - 0x400)
            n.run(0x4984B0, 0x498566)
            if not self.slot(0x3A):
                break
        else:
            raise ValueError("Dust Bunny did not leave an immediate record")
        cpu.reg_write(UC_X86_REG_ESI, self.actor)
        cpu.reg_write(UC_X86_REG_XMM4, 0)
        n.run(0x49B941, 0x49B995)
        x, y, vx, vy, ground = n.step(x, y, self.slot(0x9E), self.slot(0x9F), self.slot(0x8E),
                                        supported, self.slot(0x36), self.slot(0x37), self.slot(0x3B),
                                        self.slot(0x38), (self.slot(0xCA), self.slot(0xCB)))
        for key, value in ((0xA0, x), (0xA1, y), (0x9E, vx), (0x9F, vy), (5, ground)):
            self.set(key, value)
        remaining = n.get(self.actor - n.entity + 0x3A8, "i")[0]
        return [self.current, record + 1, max(0, remaining - 1), self.pose, x, y, vx, vy,
                *(self.slot(k) for k in (0x38, 0x17, 0x80, 0x81, 0x7C, 0x8E, 0xA8, 0xAB))]


def compare_bunnies(native, path, load, failures):
    root = load("marie")
    remaining = set(product((0, 1), (0, 1), range(3), (300, 543, 544, 600, 833, 834, 900, 1300)))
    samples = errors = trials = turns = connections = ties = approaches = armed = 0
    key = None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        tag, *fields = line.split()
        if tag == "S" and key is None:
            key = tuple(map(int, fields))
            remaining.remove(key)
            side, right, strength, gap = key
            native.set_floor(145 if side else 64)
            actor, turned, previous, contacted = None, False, 18, False
            trials += 1
        elif tag == "A" and key is not None:
            tick, move, owner, x, target, *row = (number(bits(float(v))) for v in fields)
            if tick != previous + 1 or len(row) != 23 or owner != 1:
                raise ValueError(f"Invalid Dust Bunny timeline at {key}, {tick}")
            previous = tick
            if actor is None:
                actor = Bunny(native, root, right, strength, x)
            if not contacted and row[0] != 14:
                approaches += 1
                ties += int(actor.slot(0xA0)) == int(target)
            original = actor.advance(target, row[18])
            actual = row[:14] + row[16:18]
            samples += 1
            if original != actual:
                errors += 1
                if len(failures) < 32:
                    failures.append(dict(bunny=[*key, int(tick)], actual=actual, original=original))
            if original is not None and original[8] != actor.sign:
                turned = True
            # The host supplies each completed contact, including the
            # zero-damage grab. The script decides when to rearm and exit.
            actor.set(1, row[14])
            actor.set(3, row[15])
            if row[15]:
                native.put(actor.actor + 0x2E0, "I", actor.target)
                contacted = True
        elif tag == "Z" and key is not None:
            r, s, dx, first, end, hits, life, busy = map(int, fields)
            if (not actor or (r, s, dx) != key[1:] or first != 19 or end != previous + 1 or busy
                    or actor.advance(target, row[18]) is not None):
                raise ValueError(f"Unexpected Dust Bunny exit at {key}")
            if actor.armed != hits:
                raise ValueError(f"Attack record count differs at {key}")
            armed += actor.armed
            turns += turned
            connections += contacted
            key = None
        else:
            raise ValueError(f"Invalid Dust Bunny row {tag}")
    if remaining or key is not None or not samples or not ties:
        raise ValueError("Missing Dust Bunny checks")
    return dict(trials=trials, samples=samples, approaches=approaches, reversed=turns,
                ties=ties, contacts=connections, attack_records=armed, errors=errors)


class BunnyAction(Bunny):
    """Publish the observed owner pose for the child’s crouching-kick and hurt predicates."""

    def __init__(self, native, fighter, right, strength, x):
        super().__init__(native, fighter, right, strength, x)
        self.parent = fighter["moves"]
        self.hurt = next(i for i, move in enumerate(self.parent) if move["name"] == "s.Hit")
        self.signal = next(e[2][1] for frame in self.parent[123]["frames"] for e in frame["script"]
                           if e[4] == [1, 0xAE] and e[2][0] == 0x24)
        self.last_move = None

    def update_owner(self, move, kick, right, hurt, x):
        # The interrupted fighter can still be on its attack sprite during
        # hitstop. Its tag queries already use the incoming hurt category.
        index = self.hurt if hurt else int(move)
        if index != self.last_move:
            set_categories(self.native, self.owner, self.parent[index]["categories"])
            self.last_move = index
        self.native.put(self.owner + 4 * 0x38, "f", 1 if right else -1)
        self.native.put(self.owner + 4 * 0xA0, "f", x)
        self.native.put(self.owner + 4 * 0xAE, "I", self.signal if kick else 0)

    def matches(self, condition):
        if any(t[2][0] in (25, 129) for step in condition["steps"] for t in step["tests"]):
            return False
        return AirRecords.matches(self, condition)

    def pickup(self):
        self.dispatch([[1, False, [32, bits(14.0)], [0, 0], [1, 0xAE]]])
        return self.slot(0xAE)


def compare_bunny_actions(native, path, load, failures):
    root = load("marie")
    cases = {0: (56, 58, 61, 67, 95, 132, 150), 1: (3, 67, 150), 2: (95,), 3: (95,)}
    remaining = {(side, right, mode, at) for side, right in product((0, 1), repeat=2)
                 for mode in cases for at in cases[mode]}
    samples = errors = trials = relaunched = interrupted = 0
    key = None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        tag, *fields = line.split()
        if tag == "K" and key is None:
            key = tuple(map(int, fields))
            remaining.remove(key)
            side, right, mode, at = key
            native.set_floor(145 if side else 64)
            actor, previous = None, 18
            trials += 1
        elif tag == "B" and key is not None:
            tick, move, kick, facing, hurt, x, target, idle, signal, count, contacts, *row = (
                number(bits(float(v))) for v in fields)
            if tick != previous + 1 or len(row) != 16:
                raise ValueError(f"Invalid Dust Bunny callback timeline at {key}, {tick}")
            previous = tick
            if actor is None:
                actor = BunnyAction(native, root, right, 2 if mode == 3 else 0, x)
            actor.update_owner(move, kick, facing, hurt, x)
            original = actor.advance(target, idle)
            actor.set(1, count)
            actor.set(3, contacts)
            if contacts:
                native.put(actor.actor + 0x2E0, "I", actor.target)
            samples += 1
            if original is None or row != original or signal != actor.pickup():
                errors += 1
                if len(failures) < 32:
                    failures.append(dict(callback=[*key, int(tick)], actual=[signal, *row],
                                         original=[actor.pickup(), *(original or [])]))
        elif tag == "Y" and key is not None:
            active, signal, jump, hit, first, vanish, end, hits, busy = map(int, fields)
            if busy or (first == -1) != (mode == 1 and at == 3):
                raise ValueError(f"Unexpected summon state {key}")
            if first != -1 and (actor is None or previous != end - 1 or actor.advance(target, idle) is not None):
                raise ValueError(f"Missing samples for {key}")
            relaunched += jump >= 0
            interrupted += hit >= 0
            key = None
        else:
            raise ValueError(f"Invalid Dust Bunny callback row {tag}")
    if remaining or key is not None or not samples:
        raise ValueError("Incomplete Dust Bunny callback checks")
    return dict(trials=trials, samples=samples, relaunched=relaunched,
                interruptions=interrupted, errors=errors)
