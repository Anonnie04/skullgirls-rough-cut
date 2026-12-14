"""Compare the two tracking centers, viewport and Egret carry against the installed x86 build."""

import struct

from original_commands import install_condition
from original_floor import bits, number


def read_camera(path, names):
    trials = {}
    trial = None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        tag, *fields = line.split()
        if tag == "T" and len(fields) == 3:
            key = fields[0], int(fields[1]), int(fields[2])
            if key in trials:
                raise ValueError("Duplicate camera trial")
            trial = []
            trials[key] = trial
        elif tag == "C" and len(fields) in (17, 33) and trial is not None:
            if int(fields[0]) != len(trial) - 1:
                raise ValueError(f"Missing camera frame for {key}")
            trial.append(tuple(number(bits(float(value))) for value in fields))
        else:
            raise ValueError("Unexpected camera record")
    if set(trials) != {(name, right, scene) for name in names for right in range(2) for scene in range(10)}:
        raise ValueError("Incomplete camera roster")
    for key, rows in trials.items():
        carry = key[2] >= 4
        if len(rows) != (156 if carry else 101):
            raise ValueError(f"Incomplete camera trial for {key}")
        held = [i for i, row in enumerate(rows) if len(row) > 17]
        if carry:
            if len(held) < 3 or held != list(range(held[0], held[-1] + 1)):
                raise ValueError(f"Missing rider sequence for {key}")
            if any(rows[i][17] != 1 or rows[i][18] not in (4, 5) for i in held[:-1]):
                raise ValueError(f"Unexpected rider state for {key}")
            if rows[held[-1]][17:19] != (0, 6):
                raise ValueError(f"Missing slam for {key}")
        elif held:
            raise ValueError("Unexpected rider")
    return trials


class OriginalCamera:
    """Normal match camera, with neutral effects and a 3750 by 2000 flat stage."""

    def __init__(self, native, egret):
        self.cpu, self.base, self.stack = native.cpu, native.entity, native.stack
        self.put = native.put
        self.egret = egret
        self.bodies = self.base + 0x5000, self.base + 0x7000
        self.rider = self.base + 0xB000
        cam, stage, sentinel = self.base, self.base + 0x4000, self.base + 0x9000
        self.cpu.mem_write(cam, bytes(0x10000))
        # Thread-local storage and the empty category tree used by 0069dc70.
        self.cpu.mem_map(0, 0x1000)
        self.put(0x2C, "I", cam + 0xA000)
        self.put(cam + 0xA000, "I", cam + 0xA800)
        self.put(cam + 0xA804, "I", 0x7FFFFFFF)
        self.put(0xC60314, "I", sentinel)
        self.put(sentinel, "3I", sentinel, sentinel, sentinel)
        self.put(sentinel + 13, "B", 1)
        for address, label in ((0xC5F0B8, "ThrowCamSlotsAsCameraOffset"), (0xC5F03C, "CapYPosForCamera"),
                               (0xC6DF74, "CameraIgnore"), (0xC6E194, "IgnoreThrowCameraRules"),
                               (0xC6DED8, "Shoulder")):
            self.put(address, "I", self.hash(label))
        self.put(0xC5D9F8, "I", stage)
        self.put(0xC5EA4C, "I", cam)
        self.put(cam + 0x238C, "I", stage)
        self.put(stage + 0x10, "3i", 3750, 2000, 64)
        self.put(cam + 0x508, "I", self.bodies[0])
        self.put(cam + 0x510, "I", self.bodies[1])
        self.put(cam + 0x1D4, "2I", *self.bodies)
        history, inputs = cam + 0x10000, cam + 0x10100
        end = inputs + 64 * 28
        self.put(history, "4I", inputs, end, end, 63)
        self.cpu.mem_write(inputs, bytes([8, 10, 10] + [4] * 15 + [0] * 10) * 64)
        links = egret["moves"][5]["transitions"]
        if not links or any(link["target"] != 6 for link in links):
            raise ValueError("Expected GrabLoop to Slam conditions")
        self.conditions = [install_condition(self.cpu, cam + 0x11000 + i * 1024, link["condition"])
                           for i, link in enumerate(links)]
        self.code = cam + 0x13000
        assigns = [e for e in egret["moves"][5]["script"] if e[4] in ([1, 0xAD], [1, 0xAF])]
        if len(assigns) != 3:
            raise ValueError("Unexpected screen ratio script")
        for i, (op, test, left, other, dest) in enumerate(assigns):
            following = self.code + 36 * (i + 1) if i + 1 < len(assigns) else 0
            self.put(self.code + 36 * i, "9I", *left, *other, *dest, int(test), following, op)

    @staticmethod
    def hash(label):
        value = 0x1505
        for char in label.upper().encode():
            value = (value * 33 ^ char) & 0xFFFFFFFF
        return value

    def get(self, address, fmt):
        return struct.unpack("<" + fmt, self.cpu.mem_read(address, struct.calcsize("<" + fmt)))

    def run(self, start, end):
        from unicorn.x86_const import UC_X86_REG_EIP
        self.cpu.emu_start(start, end, count=10000)
        if self.cpu.reg_read(UC_X86_REG_EIP) != end:
            raise RuntimeError(f"Camera comparison did not reach {end:#x} from {start:#x}")

    def actor(self, address, side, x, height, facing, box):
        self.put(address + 0x64, "3f", side + 1, 0, 1)
        self.put(address + 0xE0, "f", 1 if facing else -1)
        self.put(address + 0x28C, "f", 1)
        self.put(address + 0x2D0, "I", 1)
        self.put(address + 0x2D4, "II", self.bodies[side], self.bodies[1 - side])
        self.put(address + 0x2EC, "I", address + 0x1000)
        y = number(bits(height + 64))
        self.put(address + 0x2F4, "ffii", x, y, int(x), int(y))
        self.put(address + 0x330, "I", address + 0x800)
        self.put(address + 0x334, "I", 0)
        self.put(address + 0xB60, "4i", *box)
        # Single neutral move, one record with ordinary camera flags.
        self.put(address + 0x1010, "I", address + 0x1100)
        self.put(address + 0x1100, "I", address + 0x1200)
        self.put(address + 0x110C, "I", 1)
        self.put(address + 0x1200, "I", address + 0x1300)

    def attach(self, side, right, hold):
        g, victim = self.rider, self.bodies[1 - side]
        _, _, x, y, anchor, sx, sy, wall, ox, oy, sign, vx, vy, _, _, _ = hold
        if anchor not in (0, 2):
            raise ValueError("Unexpected Egret anchor")
        self.actor(g, side, x, y, right, self.egret["camera_bounds"])
        self.put(g + 0x28C, "f", wall)
        # The camera uses the physical attachment (+338). Captured
        # expression operands route through the controller's +2dc.
        self.put(g + 0x2DC, "I", victim)
        self.put(g + 0x338, "I", victim)
        self.put(victim + 0x334, "I", g)
        self.put(g + 0x1C8, "f", anchor)
        self.put(g + 0x1D4, "ff", sx, sy)
        self.put(victim + 0x290, "ff", vx, vy)
        self.put(victim + 0xE0, "f", sign)
        # The observed Shoulder displacement is relative to the sprite origin.
        self.put(victim + 0x1304, "I", victim + 0x1400)
        self.put(victim + 0x145C, "3I", victim + 0x1500, victim + 0x150C, victim + 0x150C)
        self.put(victim + 0x1500, "Iii", self.hash("Shoulder"), int(ox), int(oy))

    def update(self, snap):
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
        self.put(0, "I", 0)
        self.put(self.stack, "II", self.base + 0x18000, snap)
        self.cpu.reg_write(UC_X86_REG_ESP, self.stack)
        self.cpu.reg_write(UC_X86_REG_ECX, self.base)
        # Stop after the viewport and limits are published, before netplay.
        self.run(0x57F150, 0x580448)
        boundary, _, center, bottom = self.get(self.base + 0x1EC, "4i")
        zoom, = self.get(self.base + 0x208, "f")
        # 004981d0 reads the unmodified camera edges, even during a cut-in.
        left, right, low, high = self.get(self.base + 0x23C, "4f")
        limits = self.get(self.base + 0x264, "2i")
        return (center, boundary, zoom, bottom, left, right, number(bits(high - 64)), low - 64, *limits)

    def clipped_x(self, owner):
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
        # No directional input. 0049c840 can still move the idle owner when
        # the rear of their definition box reaches the moving boundary.
        done = self.base + 0x18000
        self.put(owner + 0x4C, "f", 0)
        self.put(owner + 0x288, "2f", 0, 1)
        self.put(self.stack, "Iff", done, 0, 0)
        self.cpu.reg_write(UC_X86_REG_ECX, owner)
        self.cpu.reg_write(UC_X86_REG_ESP, self.stack)
        self.run(0x49C840, done)
        return self.get(owner + 0x2F4, "f")[0]

    def edge(self, actor):
        from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_ESI, UC_X86_REG_ESP
        self.cpu.reg_write(UC_X86_REG_EBP, self.stack)
        self.cpu.reg_write(UC_X86_REG_ESP, self.stack - 0x400)
        self.cpu.reg_write(UC_X86_REG_ESI, actor)
        self.run(0x49BC5C, 0x49BF24)
        return self.get(actor + 0x34, "f")[0]

    def rider_ratio(self):
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
        # GrabLoop reads the current world origin and both published edges
        # before the frame advances. Use the original three assignments.
        done = self.base + 0x18000
        self.put(self.rider + 0x3C, "ff", *self.get(self.base + 0x23C, "ff"))
        self.put(self.rider + 0x280, "f", self.get(self.rider + 0x2F4, "f")[0])
        self.put(self.stack, "II", done, self.code)
        self.cpu.reg_write(UC_X86_REG_ECX, self.rider)
        self.cpu.reg_write(UC_X86_REG_ESP, self.stack)
        self.run(0x4918C0, done)
        return self.get(self.rider + 0x2B4, "f")[0]

    def can_slam(self, right):
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP
        done, history, result = self.base + 0x18000, self.base + 0x10000, self.base + 0x10800
        for command in self.conditions:
            self.put(self.stack, "7I", done, history, 0, right, self.rider, result, result + 4)
            self.cpu.reg_write(UC_X86_REG_ECX, command)
            self.cpu.reg_write(UC_X86_REG_ESP, self.stack)
            self.run(0x46DC00, done)
            if self.cpu.reg_read(UC_X86_REG_EAX) & 255:
                return True
        return False


def compare_camera(native, path, roster, load, failures):
    names = [profile["name"] for profile in roster]
    trials = read_camera(path, names)
    boxes = {name: load(name)["camera_bounds"] for name in names}
    camera = OriginalCamera(native, load("parasoul")["children"][45])
    errors = frames = carries = shifts = links = slams = ratios = 0

    def compare(kind, expected, actual):
        nonlocal errors
        if expected != actual:
            errors += 1
            if len(failures) < 20:
                failures.append(dict(camera=key, tick=int(tick), check=kind, native=expected, actual=actual))

    for key, rows in trials.items():
        name, right, trial = key
        side = int(trial >= 7)
        pair = [boxes["parasoul" if trial >= 4 else "filia"], boxes[name]]
        if side:
            pair.reverse()
        for i, row in enumerate(rows):
            tick, x1, h1, f1, x2, h2, f2, center, boundary, zoom, bottom, left, edge, top, floor, low, high, *hold = row
            camera.actor(camera.bodies[0], 0, x1, h1, f1, pair[0])
            camera.actor(camera.bodies[1], 1, x2, h2, f2, pair[1])
            carrying = hold and hold[0]
            if carrying:
                camera.attach(side, right, hold)
            frames += 1
            expected = camera.update(tick < 0)
            actual = (center, boundary, zoom, bottom, left, edge, top, floor, low, high)
            compare("view", expected, actual)
            if not carrying:
                continue
            # From the measured carry pose, predict the next bounds result,
            # caller position and authored release. Slot AD (screen ratio)
            # comes from the preceding GrabLoop record.
            carries += 1
            nxt = rows[i + 1]
            owner = camera.bodies[side]
            clipped = camera.clipped_x(owner)
            shifts += int(clipped != row[1 + 3 * side])
            compare("owner", clipped, nxt[1 + 3 * side])
            rider = camera.edge(camera.rider)
            victim = camera.edge(camera.bodies[1 - side])
            compare("edges", (rider, victim), nxt[-3:-1])
            if hold[1] == 5:
                links += 1
                slam = camera.can_slam(right)
                slams += int(slam)
                compare("slam", slam, nxt[18] == 6)
            if nxt[18] == 5:
                ratios += 1
                compare("ratio", camera.rider_ratio(), nxt[-1])
    return dict(trials=len(trials), frames=frames, carries=carries, owner_clips=shifts,
                ratios=ratios, links=links, slams=slams, errors=errors)
