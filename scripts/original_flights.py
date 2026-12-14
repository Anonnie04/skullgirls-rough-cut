"""Replay unopposed projectiles up to impact, plus George's branch after Bang."""

from original_floor import AirRecords, bits
from original_toss import spawn_at


def set_categories(native, actor, tags):
    # 00491b40 follows the current index through the move table into
    # 0069dc70. Supply that one entry and an empty dynamic category map.
    sentinel, move = actor + 0x700, actor + 0x800
    native.put(0xC60314, "I", sentinel)
    native.put(sentinel, "3I", sentinel, sentinel, sentinel)
    native.put(sentinel + 13, "B", 1)
    native.put(actor + 0x2D0, "B", 1)
    native.put(actor + 0x2EC, "I", move)
    native.put(actor + 0x330, "I", actor + 0x400)
    native.put(actor + 0x6EC, "I", actor + 0x740)
    native.put(actor + 0x740, "I", actor + 0x780)
    native.put(actor + 0x780, "I", move)
    native.put(actor + 0x9C, "f", 0)
    ptr = move + 0x100
    if len(tags) > 128:
        raise ValueError("Unexpected category count")
    native.put(move + 0x20, "3I", ptr, ptr + 4 * len(tags), ptr + 4 * len(tags))
    if tags:
        native.put(ptr, f"{len(tags)}I", *tags)


class Flight(AirRecords):
    def __init__(self, native, table, kind, right, x, y, spawn, tags):
        super().__init__(native, table, right, 0, x, y, 0, 0)
        self.kind = kind
        self.opponent = self.actor + 0x2000
        owner = native.entity + 0x7000
        native.put(self.actor + 0x2D4, "I", owner)
        native.put(owner + 0x6C, "f", 1)
        set_categories(native, self.opponent, tags)
        self.set(5, int(y <= 0))
        self.enter(0)
        self.apply(spawn["script"])

    def apply(self, script):
        # Exclude palette fetches and Bang's random sprite choice.
        # The shot's contact time and motion are independent of that choice.
        super().apply([e for e in script if e[0] != 27 and e[2][0] != 4])

    def matches(self, condition):
        # No owner hit, death or reflected state during these approaches.
        if any(t[2][0] in (9, 25, 40) for step in condition["steps"] for t in step["tests"]):
            return False
        return super().matches(condition)

    def enter(self, index):
        super().enter(index)
        for slot in (0xA4, 0xA5):
            self.set(slot, self.fighter["initial"][slot])

    def fly(self, left, right, target):
        from unicorn.x86_const import UC_X86_REG_ESP, UC_X86_REG_ECX
        native = self.native
        x, y = self.slot(0xA0), self.slot(0xA1)
        supported = self.slot(5)
        native.put(self.opponent + 0x280, "f", target)
        self.set(0x0F, left)
        self.set(0x10, right)
        if self.kind == 28 and self.current == 0 and supported:
            gate, = [v for v in self.move["transitions"] if v["target"] == 1]
            if self.matches(gate["condition"]):
                self.enter(1)
        native.put(self.actor + 0x328, "ff", 0, 0)
        native.put(self.actor + 0x2F4, "ff", x, y + native.floor)
        for _ in range(64):
            record = self.clock()
            if record >= len(self.move["frames"]):
                nxt = self.move["successor"]
                if self.kind == 32 and self.current == 1:
                    nxt = next(v["target"] for v in self.move["transitions"] if self.matches(v["condition"]))
                self.enter(nxt)
                record = self.clock()
            self.set(0xA0, x)
            self.set(0xA1, y + native.floor)
            self.run_record(record)
            # The kart and plane set facing to +1 for one immediate
            # record, read the view and then restore the original facing.
            native.cpu.reg_write(UC_X86_REG_ECX, self.actor)
            native.cpu.reg_write(UC_X86_REG_ESP, native.stack - 0x400)
            native.run(0x4984B0, 0x498566)
            if self.slot(0x3A) == 0:
                break
        else:
            raise ValueError("Nonterminating projectile record")
        motion = (self.slot(0x36), self.slot(0x37), self.slot(0x8E), self.slot(0x3B), self.slot(0x38))
        gravity, drag, offset, mode, facing = motion
        dx, dy = self.slot(0xCA), self.slot(0xCB)
        x, y, vx, vy, ground = native.step(x, y, self.slot(0x9E), self.slot(0x9F), offset,
                                           supported, gravity, drag, mode, facing, (dx, dy))
        for key, value in ((0xA0, x), (0xA1, y), (0x9E, vx), (0x9F, vy), (5, ground)):
            self.set(key, value)
        return (x, y, vx, vy, *motion)


def projectile_spawn(root, move, child):
    spawn, = [s for record in root["moves"][move]["frames"] for part in [record] + record["variants"]
              for s in part["spawns"] if s["child"] == child]
    return spawn

def read_flights(path):
    flights, responses = {}, {}
    trial = None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        tag, *row = line.split()
        if tag == "G" and len(row) == 14:
            key = row[0], *map(int, row[1:5])
            if key in responses:
                raise ValueError("Duplicate George reaction trial")
            responses[key] = (int(row[5]), row[6], *map(float, row[7:]))
        elif tag == "T" and len(row) == 4:
            key = tuple(map(int, row))
            if key in flights:
                raise ValueError("Duplicate shot trial")
            trial = []
            flights[key] = trial
        elif tag == "S" and len(row) == 6 and trial == []:
            trial.append(tuple(map(float, row)))
        elif tag == "E" and len(row) == 16 and trial:
            trial.append(tuple(map(float, row)))
        else:
            raise ValueError("Invalid flight trace")
    roster = {key[0] for key in responses}
    kinds = {167: 22, 189: 28, 193: 29, 197: 30, 210: 32, 211: 32, 212: 32}
    if set(flights) != {(m, k, r, s) for m, k in kinds.items() for r in range(2) for s in range(4)}:
        raise ValueError("Missing projectile flight")
    if len(roster) != 18 or set(responses) != {(n, s, r, b, d) for n in roster for s in range(2)
                                              for r in range(2) for b in range(2)
                                              for d in (0, 7, 14, 17, 18, 24)}:
        raise ValueError("Missing George launch after Bang")
    return flights, responses


def compare_flights(native, path, load, failures):
    native.set_floor(64)
    trials, reactions = read_flights(path)
    peacock, parasoul = load("peacock"), load("parasoul")
    errors = samples = contacts = high = 0

    def compare(key, tick, expected, actual):
        nonlocal errors
        if len(expected) != len(actual) or any(x != y and bits(x) != bits(y) for x, y in zip(expected, actual)):
            errors += 1
            if len(failures) < 20:
                failures.append(dict(flight=key, tick=tick, native=expected, actual=actual))

    # Read the installed categories once per defender. The two attacks
    # start directly. Reaction timers below are host regression checks.
    last = None
    launch = projectile_spawn(peacock, 190, 28)
    for key, row in reactions.items():
        name, side, right, blocked, delay = key
        if name != last:
            definition = peacock if name == "peacock" else parasoul if name == "parasoul" else load(name)
            categories = {move["name"]: move["categories"] for move in definition["moves"]}
            if name == "filia":
                idle = categories["Stand"]
            last = name
        tick, defense, hit, stun, blockstun, marked, height, velocity, variant = row
        expected_hit = int(not blocked and delay < 18)
        expected_guard = int(blocked and delay < 12)
        entry = "s.HitMid1" if expected_hit else "s.BlockStun_Mid" if expected_guard else "Stand"
        if defense != entry or tick != 10:
            raise ValueError(f"Unexpected George setup in {key} at {tick} in {defense}")
        tags = categories[entry]
        x, y = spawn_at(native, right, launch, 1615 if right else 2135, 0, 1, 1)
        actor = Flight(native, peacock["children"][28], 28, right, x, y, launch, tags)
        _, first_y, _, first_vy, *_ = actor.fly(1235, 2515, 2135 if right else 1615)
        high += int(first_vy > 6)
        expected = (expected_hit, max(0, 18 - delay) if not blocked else 0,
                    max(0, 12 - delay) if blocked else 0, int(0x26DCC58C in tags),
                    first_y, first_vy, actor.slot(0xA9))
        compare(key, tick, expected, (hit, stun, blockstun, marked, height, velocity, variant))

    # The reference starts at the recorded emission, with the point
    # position, scale, view edges and target location supplied by the host.
    for key, trial in trials.items():
        entry, child, right, style = key
        start, *frames = trial
        tick, move, px, py, sx, sy = start
        root = parasoul if child == 32 else peacock
        launch_record = entry + 1 if child in (28, 29, 30) else entry
        if move != launch_record or not frames or len(frames) > 260:
            raise ValueError(f"Unexpected shot entry {key}")
        spawn = projectile_spawn(root, launch_record, child)
        x, y = spawn_at(native, right, spawn, px, py, sx, sy)
        actor = Flight(native, root["children"][child], child, right, x, y, spawn, idle)
        for i, frame in enumerate(frames):
            left, right_edge, target, damage = frame[-4:]
            expected = actor.fly(left, right_edge, target)
            compare(key, i, (tick + i, actor.current, *expected), (*frame[:2], *frame[3:-4]))
            if child != 22:
                compare(key, i, (actor.previous,), (frame[2],))
            if damage and i != len(frames) - 1:
                raise ValueError("Trace continued past first contact")
            samples += 1
        contacts += int(bool(frames[-1][-1]))
    if contacts != 50 or samples != 2502:
        raise ValueError(f"Unexpected flight length {samples} or contact count {contacts}")
    return dict(trials=len(trials), samples=samples, contacts=contacts, george=len(reactions), high=high, errors=errors)
