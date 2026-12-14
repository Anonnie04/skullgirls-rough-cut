"""Check Umbrella's s.HK crossing, contact and landing against the installed game."""

from original_floor import AirRecords, OriginalFloor, bits
from original_double import displacement
from original_attacker_motion import feedback
from original_wish_maker import install_capture_link


class KickMotion(AirRecords):
    """Evaluate s.HK_Jump's step separately from the crossing test."""

    def advance(self, tick):
        native = self.native
        x, y = self.slot(0xA0), self.slot(0xA1)
        dx = dy = 0.
        current = bytearray(self.neutral)
        if tick < 2:
            current[8] = current[9] = tick
        native.cpu.mem_write(self.inputs + 63 * 28, bytes(current))
        for _ in range(64):
            record = self.clock()
            if record >= len(self.move["frames"]):
                self.enter(self.move["successor"])
                continue
            # 004981d0 reloads the current world coordinates before every
            # immediate record. 004984b0 accumulates pending movement.
            self.set(0xA0, x)
            self.set(0xA1, y + native.floor)
            self.run_record(record)
            sx, sy = displacement(self, x, y + native.floor)
            dx += sx
            dy += sy
            if not self.slot(0x3A):
                break
        else:
            raise ValueError("Nonterminating s.HK records")
        offset = self.slot(0x8E)
        x, y, vx, vy, ground = native.step(x, y, self.slot(0x9E), self.slot(0x9F), offset,
                                           self.slot(5), self.slot(0x36), self.slot(0x37),
                                           self.slot(0x3B), self.slot(0x38), (dx, dy))
        for slot, value in ((0xA0, x), (0xA1, y), (0x9E, vx), (0x9F, vy)):
            self.set(slot, value)
        return x, y, vy, offset, ground


def compare_kicks(path, load, cpu, a, b, stack, put, read, entity, contact, failures):
    fighter = load("umbrella")
    loop = fighter["moves"][143]
    hit, = [v["hit"] for v in loop["tick"]["frame"]["variants"] if v.get("hit")]
    desc = [hit[k] for k in ("stun", "damage", "chip", "stop", "reaction", "height",
                              "strength", "hit_flags", "extra_flags", "meter")] + hit["responses"]
    condition, = [link["condition"] for link in loop["transitions"] if link["target"] == 144]

    def resolve(row, blocked=False):
        def boxes():
            x, y, facing, sx, sy, mask, count = (float(next(row)) for _ in range(7))
            rects = [int(next(row)) for _ in range(4 * int(count))]
            return [int(x), int(y), int(facing), sx, sy, 0, 0, mask], [int(count)] + rects

        attacker, active = boxes()
        victim, hurt = boxes()
        if next(row, None) is not None:
            raise ValueError("Extra s.HK fields")
        entity(a, 1, iter(attacker + desc + active), True)
        entity(b, 2, iter(victim + [0] * 15))
        put(a + 0x2D4, "II", a, b)
        put(a + 0x6C, "f", 1)
        put(a + 0xF8, "f", 2)
        put(b + 0x2D4, "II", b, a)
        put(b + 0x6C, "f", 1)
        put(b + 0x14, "f", int(victim[1] <= 0))
        put(b + 0xF8, "f", 1 if victim[1] > 0 else 2)
        if blocked:
            put(b + 0xF0, "f", 1)
        put(b + 0x366, "B", 64)
        put(b + 0x378, "I", 0)
        put(b + 0x364, "B", 0)
        end = b + 0x900 + 16 * hurt[0]
        put(b + 0x874, "III", b + 0x900, end, end)
        put(b + 0x900, f"{4 * hurt[0]}i", *hurt[1:])
        success = install_capture_link(cpu, a, b, put, hit, condition)
        accepted = contact(a, b, blocked, capture=False if blocked else "entry")[0]
        if accepted and not blocked and read(a + 0x2EC, "I")[0] != success:
            raise RuntimeError("Missing s.HK success link")
        return accepted

    # Isolate the record interpreter's scratch actors from the two
    # contact actors, the game's category map and its mode state.
    cpu.mem_map(0x2030000, 0x20000)
    native = OriginalFloor(cpu, 0x2030000, stack, floor=64)
    cache = {}

    def approach(right, distance, tier=3, target=()):
        key = right, distance, tier, target
        if key in cache:
            return cache[key]
        x = 1500.25 if right else 2249.75
        actor = KickMotion(native, fighter, right, 5, x, 0, 0, 0)
        actor.enter(141)
        actor.set(5, 1)
        actor.set(0x3E, 2)
        actor.set(0x7E, 0)
        actor.set(0x68, tier)
        put(actor.actor + 0x2000 + 0x280, "f", x + actor.sign * distance)
        frames = []
        activation = -1
        for tick in range(96 if distance == 875 else 45):
            if target:
                # Body separation and movement by the other player can shift
                # both origins between ticks. The standing tests above run
                # continuously with no external corrections.
                actor.set(0xA0, target[2*tick])
                put(actor.actor + 0x2000 + 0x280, "f", target[2*tick+1])
            for link in actor.move["transitions"]:
                if link["target"] == 146 and actor.matches(link["condition"]):
                    actor.enter(146)
                    break
            x, y, vy, offset, ground = actor.advance(tick)
            actor.set(5, ground)
            frames.append((actor.current, actor.previous, actor.pose, x, y, actor.slot(0x9E), vy, offset))
            if actor.current == 143 and actor.slot(0xAF) == 1:
                activation = tick
                break
        cache[key] = activation, frames
        return activation, frames

    # Contact can execute the full actor update. Keep the isolated
    # motion blocks separate from cached calls into that same routine.
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    cpu.ctl_flush_tb()
    moving = {}
    # Compare each starting tier using the original manager's thresholds.
    # Its owner is the point fighter with no prior resource adjustment.
    manager = fighter["children"][0]
    thresholds = manager["moves"][0]["tick"]["frame"]["variants"][13]["script"][4:]
    tiers = {}
    for level in (1000, 900, 450, 90):
        body = AirRecords(native, manager, True, 0, 0, 0, 0, 0)
        owner = body.actor + 0x2000
        put(body.actor + 0x2D4, "I", owner)
        put(owner + 0x6A * 4, "f", level)
        put(owner + 0x64 * 4, "f", 0)
        body.apply(thresholds)
        tiers[level] = int(body.slot(0xAB))
    for line in lines:
        if line.startswith("K "):
            row = line.split()
            name, side, right, level, motion = row[1], *map(int, row[2:6])
            key = name, side, right, level, motion
            if key in moving or int(row[6]) != tiers[level]:
                raise ValueError(f"Invalid s.HK Hunger trace {key}")
            moving[key] = approach(right, 0, tiers[level], tuple(map(float, row[14:104])))
        if line.startswith("C "):
            _, _, right, gap, *_ = line.split()
            approach(int(right), float(gap))
    responses = {}
    for frames in moving.values():
        tick, trajectory = frames
        if tick >= 0:
            vx, vy = trajectory[tick][5:7]
            if (vx, vy) not in responses:
                responses[vx, vy] = feedback(native, fighter, hit, 0, 1, 1, vx, vy)[:2]
    cpu.ctl_flush_tb()
    samples = captures = probes = last = 0
    trials, paths = set(), set()
    moving_hits = moving_blocks = 0
    for line in lines:
        tag, *fields = line.split()
        if tag == "K":
            key = fields[0], *map(int, fields[1:5])
            trigger, frames = moving[key]
            active, caught, impact, damage, block, stop = map(int, fields[6:12])
            speed = float(fields[12])
            if trigger != active:
                failures.append(dict(motion=key, native=trigger, actual=active))
                continue
            if trigger >= 0 and list(map(bits, frames[trigger][3:5])) != [bits(float(s)) for s in fields[103:105]]:
                failures.append(dict(moving_xy=key, native=frames[trigger][3:5], actual=fields[103:105]))
            guarding = key[-1] in (3, 4)
            touched = trigger >= 0 and resolve(iter(fields[103:]), guarding)
            expected = trigger if touched and not guarding else -1
            blocked = trigger if touched and guarding else -1
            if caught != expected or block != blocked or (caught < 0 and (impact != -1 or damage)) or (
                    caught >= 0 and (impact <= caught or damage != 1200)):
                failures.append(dict(moving_contact=key, native=[expected, blocked], observed=[caught, block], damage=damage))
            if blocked >= 0 and [stop, speed] != responses[frames[trigger][5:7]]:
                failures.append(dict(block_motion=key, original=responses[frames[trigger][5:7]], actual=[stop, speed]))
            moving_hits += expected >= 0
            moving_blocks += blocked >= 0
            continue
        if tag == "P":
            right, tick = map(int, fields[:2])
            if (right, tick) in paths or len(fields) != 10:
                raise ValueError("Invalid s.HK motion trace")
            paths.add((right, tick))
            _, path_frames = approach(right, 875)
            expected = path_frames[tick]
            actual = tuple(map(float, fields[2:]))
            if list(map(bits, expected)) != list(map(bits, actual)):
                failures.append(dict(whiff=right, tick=tick, native=expected, actual=actual))
            samples += 1
            continue
        name, direction, distance, *row = fields
        right, gap = int(direction), float(distance)
        key = name, right, gap
        if tag != "C" or key in trials:
            raise ValueError("Invalid s.HK crossover trace")
        trials.add(key)
        active, caught, impact, damage = map(int, row[:4])
        if active < 0 and len(row) != 4:
            raise ValueError("Boxes on inactive s.HK")
        trigger, frames = approach(right, gap)
        detected = -1
        if active != trigger:
            failures.append(dict(crossing=key, native=trigger, actual=active))
        if active >= 0:
            if trigger >= 0:
                xy = frames[trigger][3:5]
                if list(map(bits, xy)) != [bits(float(i)) for i in row[4:6]]:
                    failures.append(dict(position=key, native=xy, actual=row[4:6]))
            probes += 1
            if resolve(iter(row[4:])):
                captures += 1
                last += int(trigger == 44)
                detected = trigger
        if caught != detected or (caught == -1 and (impact != -1 or damage != 0)) or (
                caught >= 0 and (impact <= caught or damage != 1200)):
            failures.append(dict(capture=key, native=detected, observed=caught, impact=impact, damage=damage))
    roster = {name for name, _, _ in trials}
    expected_paths = {(r, t) for r in range(2) for t in range(96)}
    expected_trials = {(n, r, d) for n in roster for r in range(2)
                       for d in (440, 549, 550, 564, 565, 600)}
    for r in range(2):
        expected_trials.add(("filia", r, 875))
        expected_trials.update(("filia", r, i * 0.25) for i in range(548 * 4, 566 * 4 + 1))
    from itertools import product
    if set(moving) != set(product(roster, range(2), range(2), tiers, range(5))):
        raise ValueError("Incomplete moving s.HK trials")
    if len(roster) != 18 or trials != expected_trials or paths != expected_paths:
        raise ValueError("Incomplete s.HK traces")
    return dict(trials=len(trials), samples=samples, probes=probes, captures=captures, final_tick=last,
                moving=len(moving), moving_hits=moving_hits, moving_blocks=moving_blocks)
