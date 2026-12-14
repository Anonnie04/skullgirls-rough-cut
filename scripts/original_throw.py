"""Replay Fukua's five-bar throw through the installed record, input and motion routines."""

from itertools import product
import struct

from original_floor import AirRecords, bits, number


class ThrowRecords(AirRecords):
    def __init__(self, native, table, facing, x=1875, y=0):
        super().__init__(native, table, facing, 0, x, y, 0, 0)
        self.other = self.actor + 0x2000
        self.set(0x1B, 1)
        self.set(0x42, 500)
        self.set(0x14, 120)
        self.set(5, 1)

    def apply(self, script):
        # Restrict evaluation to local slots and captured-victim writes.
        # 41 writes use the victim's defaults, including its own gravity.
        self.dispatch([e for e in script if e[4][0] in (1, 0x41) and e[0] != 27])

    def other_slot(self, slot):
        return struct.unpack("<f", self.native.cpu.mem_read(self.other + slot * 4, 4))[0]

    def next_record(self):
        record = self.clock()
        if record == len(self.move["frames"]):
            self.enter(self.move["successor"])
            record = self.clock()
        for slot in (0x73, 0x74):
            self.set(slot, 0)
        self.run_record(record)
        return self.move["frames"][record]


def owner_events(native, fukua, victim, right):
    actor = ThrowRecords(native, fukua, right)
    actor.enter(168)
    defaults = actor.other + 0x400
    native.put(actor.other + 0x2E8, "I", defaults)
    native.put(defaults, f"{len(victim['initial'])}f", *victim["initial"])
    native.put(actor.other + 0x6C, "f", 1)
    tick = 0
    height = 0
    result = {}
    for _ in range(400):
        actor.set(0xA1, height + native.floor)
        frame = actor.next_record()
        current = actor.current
        if current == 168:
            if actor.slot(0xAA) == 500:
                result.setdefault("debit", tick)
            if frame["hit"]:
                # The fixture overlaps on the first active frame. 004a0f89
                # rescans links and 004a0fb9 advances the catch this tick.
                actor.set(1, 1)
                gate, = [k for k in actor.move["transitions"] if k["target"] == 170]
                if not actor.matches(gate["condition"]):
                    raise ValueError("Missing SuperThrowSuccess link")
                result["grab"] = tick
                native.put(actor.actor + 0x2DC, "I", actor.other)
                actor.enter(170)
                continue
        elif current == 170:
            if actor.slot(0x73):
                result["grab_hits"] = int(actor.slot(0x73))
            if actor.slot(0x6F) < 0:
                result.setdefault("release", tick)
            if frame["spawns"]:
                spawn, = frame["spawns"]
                if spawn["child"] != 0:
                    raise ValueError("Unexpected landing controller")
                result["spawn"] = tick
            height = native.step(1875, height, 0, 0, 0, height == 0, 0, 0, 0, 1,
                                 (0, actor.slot(0xA1) - (height + native.floor)),
                                 collide=bool(actor.slot(0xA2)))[1]
            if height < 0:
                result.setdefault("low", tick)
                result["height"] = height
            elif "low" in result:
                result.setdefault("restore", tick)
        elif current == 21:
            result["done"] = tick
            result["launch"] = [actor.other_slot(i) for i in (0x9E, 0x9F, 0x38, 0xB0, 0x5D)]
            return result
        elif current != 171:
            raise ValueError("Unexpected throw successor")
        tick += int(not actor.slot(0x3A))
    raise ValueError("Unfinished throw")


def launch(native, victim, right, controls, x, y, positions):
    vx, vy, sign, exit_code, reaction = controls
    body = ThrowRecords(native, victim, not right, x, y)
    body.set(5, 0)
    body.set(0xB0, exit_code)
    body.set(0x5D, reaction)
    body.set(0x38, sign)
    body.set(0x9E, vx)
    body.set(0x9F, vy)
    moves = victim["moves"]
    entry = next(v for v in moves if v["name"] == "Throw_Stun_Exit_And_DeathVO_Check")
    for expected in ("j.Hit_NoCombometer", "Hit_Tripped"):
        index = next(k["target"] for k in entry["transitions"] if body.matches(k["condition"]))
        entry = moves[index]
        if entry["name"] != expected:
            raise ValueError(f"Unexpected throw dispatch to {entry['name']}")
    body.enter(index)
    samples = [(y, 0., x)]
    for _ in range(200):
        dy = 0
        for _ in range(10):
            body.set(0xA1, y + native.floor)
            body.next_record()
            dy += body.slot(0xA1) - (y + native.floor)
            if not body.slot(0x3A):
                break
        else:
            raise ValueError("Nonterminating trip")
        # Body separation is compared independently. Use the measured X
        # after separation as the starting point for the next movement tick.
        if len(samples) > len(positions):
            raise ValueError('Flight ended before the original landing')
        x = positions[len(samples) - 1]
        x, y, vx, vy, landed = native.step(x, y, vx, vy, 0, False, body.slot(0x36), body.slot(0x37),
                                          body.slot(0x3B), sign, (0, dy))
        body.set(0x9E, vx)
        body.set(0x9F, vy)
        if landed:
            return samples, vy
        samples.append((y, vy, x))
    raise ValueError("Missing ground contact")


def landing_event(native, fukua, right, interval, vy):
    # Controller 0 tracks the released victim as its last contact. It
    # starts child 1 only after the victim returns to the floor.
    controller = ThrowRecords(native, fukua["children"][0], right)
    controller.enter(0)
    native.put(controller.actor + 0x2E0, "I", controller.other)
    gate, = controller.move["transitions"]
    for i in range(interval + 1):
        native.put(controller.other + 5 * 4, "f", int(i == interval))
        native.put(controller.other + 0x9F * 4, "f", vy[i])
        if i and controller.matches(gate["condition"]):
            if i != interval:
                raise ValueError("Early release from landing controller")
            controller.enter(gate["target"])
            break
        controller.next_record()
    else:
        raise ValueError("No landing event")
    spawn, = controller.move["frames"][0]["spawns"]
    blast = ThrowRecords(native, fukua["children"][spawn["child"]], right)
    blast.enter(0)
    for tick in range(32):
        for _ in range(10):
            frame = blast.next_record()
            hit = frame["hit"]
            if hit:
                if hit["damage"]:
                    # The incoming script raises the victim's combo scale
                    # for subsequent attacks. The hit itself has base damage.
                    blast.set(0x53, 1)
                    blast.apply([e for e in hit["scripts"][0] if e[4] == [1, 0x53]])
                    return tick, hit["damage"], blast.slot(0x53)
                if tick:
                    raise ValueError("Late initial landing hit")
            if not blast.slot(0x3A):
                break
    raise ValueError("Missing damaging record")


def compare_throw(native, path, roster, load, failures):
    native.set_floor(64)
    rows = {}
    samples = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        tag, *fields = line.split()
        if tag == "Y" and len(fields) == 5:
            samples.append(tuple(number(bits(float(v))) for v in fields))
        elif tag == "T" and len(fields) == 24:
            key = fields[0], int(fields[1]), int(fields[2])
            if key in rows or not samples:
                raise ValueError("Missing or duplicate throw trajectory")
            rows[key] = tuple(map(float, fields[3:])), samples
            samples = []
        else:
            raise ValueError(f"Unexpected throw row {line}")
    names = [v["name"] for v in roster]
    if samples or set(rows) != set(product(names, range(2), range(2))):
        raise ValueError("Incomplete throw roster")
    count = errors = separations = 0
    fukua = load("fukua")
    for name in names:
        victim = load(name)
        for right, side in product(range(2), repeat=2):
            trial = name, side, right
            summary, samples = rows[trial]
            events = owner_events(native, fukua, victim, right)
            positions = [row[4] for row in samples]
            expected, last_velocity = launch(native, victim, right, events["launch"], samples[0][3],
                                             samples[0][1], positions)
            if len(samples) != len(expected):
                raise ValueError(f"Flight length changed for {trial}")
            release = events["release"]
            for i, (row, point) in enumerate(zip(samples, expected)):
                count += 1
                separations += row[3] != row[4]
                if row[:4] != (release + i, *point):
                    errors += 1
                    if len(failures) < 20:
                        failures.append(dict(launch=trial, actual=row[:4], original=(release + i, *point)))
            landing = release + len(expected)
            velocities = [v for _, v, _ in expected[events["spawn"] - release:]] + [last_velocity]
            delay, damage, scale = landing_event(native, fukua, right, landing - events["spawn"], velocities)
            (start, debit, freeze, grabbed, released, height, peak, speed, armed, pop, big, lost,
             hits, multiplier, distance, meter, done, recovered, low, restored, drop) = summary
            observed = (start, debit, grabbed, released, armed, pop, big, lost, hits, multiplier, done,
                        low, restored, drop, bits(peak), bits(speed))
            result = (168, events["debit"], events["grab"], release, events["spawn"], landing,
                      landing + delay, damage, events["grab_hits"] + 1, scale, events["done"],
                      events["low"], events["restore"], events["height"], bits(max(y for y, _, _ in expected)),
                      bits(max(v for _, v, _ in expected)))
            if observed != result:
                errors += 1
                if len(failures) < 20:
                    failures.append(dict(throw=trial, actual=observed, original=result))
    return dict(attempts=len(rows), flight_samples=count, separated=separations, errors=errors)
