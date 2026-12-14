"""Compare Big Band's five-bar activation, time limit, follow-up and release.

Start with the observed fighter state before the final button of the
command. Use the installed game's predicates, record clock and scripts.
The contact count and hit pauses come from the match. These checks do
not infer contact, damage or team interactions from the animation alone.
"""

from itertools import product
import struct

from original_flights import set_categories
from original_floor import AirRecords


class LevelFive(AirRecords):
    def __init__(self, native, fighter, right, start, meter, initial):
        super().__init__(native, fighter, right, 0, 1875, 64, 0, 0)
        self.history_data = bytearray(self.neutral * 64)
        self.held = 0
        self.current = start
        self.move = fighter["moves"][start]
        for slot, value in ((5, 1), (6, 0), (7, 0), (0x3E, 2), (0x85, 1), (0x42, meter),
                            (0x1B, 1), (0x1E, 0)):
            self.set(slot, value)
        slots = (0x86, 0xA8, 0xA9, 0xAA, 0xAB, 0xAD, 0x9E)
        for index, value in zip(slots, initial, strict=True):
            self.set(index, value)
        set_categories(native, self.actor, self.move["categories"])
        self.descriptors = {}
        self.hit = None
        self.damage = self.armed = 0
        for move in fighter["moves"][219:228]:
            frames = move["frames"] + ([move["tick"]["frame"]] if move.get("tick") else [])
            for frame in frames:
                for part in [frame, *frame["variants"]]:
                    if part["hit"] or part.get("clear_hit"):
                        self.descriptors[id(part["script"])] = part["hit"]
        for keys in (16, 132, 16):
            self.sample(keys)

    def sample(self, keys):
        sample = bytearray(self.neutral)
        sample[0] = {0: 8, 1: 4, 2: 0, 4: 2, 5: 3, 6: 1}[keys & 15]
        buttons = keys >> 4
        for i in range(6):
            bit = 1 << i
            if buttons & bit:
                sample[3 + i] = 3 if self.held & bit else 0
            elif self.held & bit:
                sample[3 + i] = 1
        self.held = buttons
        for i in (0, 1):
            src = sample[3 + 3 * i:6 + 3 * i]
            for n in (1, 2, 3):
                sample[8 + 2 * n - i] = next((key for key in (0, 1, 3) if src.count(key) >= n), 4)
        self.history_data[:-28] = self.history_data[28:]
        self.history_data[-28:] = sample
        self.native.cpu.mem_write(self.inputs, bytes(self.history_data))

    def enter(self, index):
        super().enter(index)
        for slot in (1, 2, 3):
            self.set(slot, 0)

    def apply(self, script):
        if id(script) in self.descriptors:
            self.hit = self.descriptors[id(script)]
            self.damage = self.hit["damage"] if self.hit else 0
            self.armed += self.damage != 0
        self.dispatch([e for e in script if e[4][0] in (1, 0x11, 0x19, 0x20)])

    def advance(self, keys, contacts):
        self.sample(keys)
        self.set(3, contacts)
        for _ in range(48):
            for link in self.move["transitions"]:
                if 219 <= link["target"] <= 227 and self.matches(link["condition"], buffered=True):
                    self.enter(link["target"])
                    break
            if not 219 <= self.current <= 227:
                return None
            record = self.clock()
            if record >= len(self.move["frames"]):
                nxt = self.move["successor"]
                if not 219 <= nxt <= 227:
                    return None
                self.enter(nxt)
                continue
            self.set(0x3D, 0)
            self.run_record(record)
            if not self.slot(0x3A):
                break
        else:
            raise ValueError("Nonterminating Big Band record")
        # Run one movement step per active tick, including the drag after
        # the finisher. Start each step away from edges and body collisions.
        _, _, vx, vy, _ = self.native.step(1875, 0, self.slot(0x9E), self.slot(0x9F), 0, 1,
                                           self.slot(0x36), self.slot(0x37), self.slot(0x3B), self.sign)
        self.set(0x9E, vx)
        self.set(0x9F, vy)
        remaining = struct.unpack("<i", self.native.cpu.mem_read(self.actor + 0x3A8, 4))[0]
        return [self.current, record + 1, max(0, remaining - 1), self.pose, self.slot(0x42),
                self.slot(0x47), self.slot(0xA8), self.slot(0xA9), self.slot(0xAA), self.slot(0xAB),
                self.damage, vx, self.slot(0x3D)]


def compare_level_five(native, path, load, failures):
    fighter = load("bigband")
    remaining = set(product((0, 1), (0, 1), range(11)))
    samples = errors = activations = releases = rushes = strikes = 0
    scenario = actor = None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        record, *fields = line.split()
        if record == "S" and scenario is None:
            scenario = tuple(map(int, fields))
            remaining.remove(scenario)
            side, right, trial = scenario
            previous, frozen, active = 2, 0, 0
            released = None
        elif record == "P" and scenario is not None and actor is None:
            start, meter = map(int, fields[:2])
            if start not in (111, 115, 116):
                raise ValueError(f"Unexpected entry record {start}")
            actor = LevelFive(native, fighter, right, start, meter, map(float, fields[2:]))
        elif record == "A" and actor is not None:
            tick, keys, contacts = map(int, fields[:3])
            actual = list(map(float, fields[3:]))
            if tick <= previous or (previous == 2 and (tick != 3 or keys != 32)):
                raise ValueError("Invalid level-five input timeline")
            previous = tick
            was_frozen = actor.slot(0x47) != 0
            original = actor.advance(keys, contacts)
            if was_frozen and actor.slot(0x47) == 0:
                # Release and the first rush hit can share the same tick.
                delay = native.get(actor.actor - native.entity + 0x2000 + 0xD0, "f")[0]
                released = delay, actor.hit["stop"] if actor.hit else 0
            samples += 1
            activations += tick == 3
            if original is not None:
                frozen += original[5] != 0
                active += original[0] == 226
            if actual != original:
                errors += 1
                if len(failures) < 32:
                    failures.append(dict(level_five=[*scenario, tick], actual=actual, original=original))
        elif record == "Z" and actor is not None:
            end, pause, freeze, ticks, _, _, _, _, _, overlap = map(int, fields)
            if trial == 3:
                if previous != 2 or end != -1 or actor.advance(32, 0) is not None:
                    raise ValueError("Unexpected activation below five bars")
            else:
                if previous < 3 or end != previous + 1 or actor.advance(0, 0) is not None:
                    raise ValueError(f"Unexpected recovery in {scenario}")
                if released is None:
                    raise ValueError(f"Missing release in {scenario}")
                delay, hit_pause = released
                original = [max(delay, hit_pause if overlap else 0), frozen, active]
                if [pause, freeze, ticks] != original:
                    errors += 1
                    if len(failures) < 32:
                        failures.append(dict(release=scenario, actual=[pause, freeze, ticks], original=original))
                strikes += actor.armed
                releases += 1
                rushes += active != 0
            actor = scenario = None
        else:
            raise ValueError(f"Unexpected level-five record {record}")
    if remaining or scenario is not None or not samples:
        raise ValueError("Incomplete Big Band comparison")
    return dict(samples=samples, activations=activations, releases=releases, rushes=rushes,
                attack_records=strikes, errors=errors)
