"""Run circular motions and the original LP+LK command predicates."""

from collections import Counter
from itertools import product
import struct

from original_commands import install_condition


class OriginalRotation:
    def __init__(self, cpu, entity):
        self.cpu, self.entity = cpu, entity
        self.inputs = entity + 0x1000
        self.history, self.result = entity + 0x1800, entity + 0x1900
        self.stack, self.stop = entity + 0x1F000, entity + 0x1F800
        self.reset()

    def put(self, address, fmt, *values):
        self.cpu.mem_write(address, struct.pack("<" + fmt, *values))

    def reset(self):
        self.cpu.mem_write(self.entity, bytes(0x400))
        self.put(self.entity + 0x343, "b", -1)
        for where in (self.history, self.entity + 0x3B4):
            self.put(where, "4I", self.inputs, self.inputs + 64 * 28, self.inputs + 64 * 28, 63)

    def run(self, address, this, *args):
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP, UC_X86_REG_EIP
        self.put(self.stack, f"{len(args) + 1}I", self.stop, *args)
        self.cpu.reg_write(UC_X86_REG_ECX, this)
        self.cpu.reg_write(UC_X86_REG_ESP, self.stack)
        self.cpu.emu_start(address, self.stop, count=10000)
        if self.cpu.reg_read(UC_X86_REG_EIP) != self.stop:
            raise RuntimeError(f"Rotation check did not return from {address:#x}")
        return self.cpu.reg_read(UC_X86_REG_EAX) & 255

    def step(self, direction, right):
        self.put(self.inputs + 63 * 28, "B", direction)
        self.put(self.entity + 0xE0, "f", 1 if right else -1)
        self.run(0x4A3810, self.entity, 1)
        state = struct.unpack("<3b", self.cpu.mem_read(self.entity + 0x341, 3))
        turn, = struct.unpack("<f", self.cpu.mem_read(self.entity + 0x8C, 4))
        return (*state, turn)

    def links(self, fighter, source, target):
        # The optional single-button shortcut requires a separate control
        # setting. Include all six LP+LK orders from the standing move.
        commands = [link["condition"] for link in fighter["moves"][source]["transitions"]
                    if link["target"] == target and
                    any(test[2] == [1, 0x23] for test in link["condition"]["steps"][0]["tests"])]
        if len(commands) != 6:
            raise ValueError("Unexpected rotation links")
        return [install_condition(self.cpu, self.entity + 0x2000 + i * 1024, condition)
                for i, condition in enumerate(commands)]

    def inputs_for(self, right, reverse, route, delay):
        path = ["0246", "0123456", "0245", "02426", "046", "0246"][route]
        directions = [(4 - int(n)) % 8 if reverse else int(n) for n in path]
        directions.extend([directions[-1] if route == 5 else 8] * delay)
        self.reset()
        samples = bytearray([8, 10, 10] + [4] * 15 + [0] * 10) * 64
        for i, direction in enumerate(directions, 64 - len(directions)):
            samples[28 * i] = direction
            *_, turn = self.step(direction, right)
        self.put(self.entity + 5 * 4, "f", 1)
        self.put(self.entity + 0x85 * 4, "f", 1)
        return samples, turn

    def accepted(self, samples, nodes, right, meter, split):
        controls = samples.copy()
        for slot, group, tick in ((0, 7, min(0, split)), (3, 6, min(0, -split))):
            start = (63 + tick) * 28 + 3
            controls[start + slot] = controls[start + group] = 0
            if tick < 0:
                controls[start + 28 + slot] = controls[start + 28 + group] = 1
        self.cpu.mem_write(self.inputs, bytes(controls))
        self.put(self.entity + 0x42 * 4, "f", meter * 100)
        return any(self.run(0x46DC00, node, self.history, 0, right, self.entity,
                            self.result, self.result + 4) for node in nodes)


def compare_rotations(trace, load, cpu, entity, failures):
    native = OriginalRotation(cpu, entity)
    motions = {}
    counts = Counter()
    errors = samples = 0
    for line in trace.read_text(encoding="utf-8").splitlines():
        tag, *fields = line.split()
        if tag == "S":
            index, direction, facing, *observed = map(int, fields)
            if index != samples:
                raise ValueError("Out of order rotation sample")
            expected = native.step(direction, facing)
            if tuple(observed) != expected:
                errors += 1
                if len(failures) < 12:
                    failures.append(dict(rotation=index, actual=observed, original=expected))
            samples += 1
        elif tag == "R":
            name, *args = fields
            right, reverse, bars, route, delay, split, turn, accepted = map(int, args)
            key = name, right, reverse, bars, route, delay, split
            if key in motions:
                raise ValueError(f"Duplicate rotation {key}")
            motions[key] = turn, accepted
        else:
            raise ValueError("Unexpected rotation row")
    if samples != 4096:
        raise ValueError("Incomplete signed rotation state trace")
    total = len(motions)
    for name, source, target, cost in (("cerebella", 20, 218, 1), ("fukua", 21, 168, 5),
                                       ("beowulf", 21, 254, 3), ("umbrella", 21, 253, 0)):
        nodes = native.links(load(name), source, target)
        for right, reverse, route, delay in product(range(2), range(2), range(6), range(11)):
            controls, turn = native.inputs_for(right, reverse, route, delay)
            for bars, split in product(range(max(0, cost - 1), cost + 1), range(-4, 5)):
                key = name, right, reverse, bars, route, delay, split
                observed = motions.pop(key)
                accepted = native.accepted(controls, nodes, right, bars, split)
                counts[name] += accepted
                if observed != (turn, accepted):
                    errors += 1
                    if len(failures) < 12:
                        failures.append(dict(rotation=key, actual=observed, original=(turn, accepted)))
    if motions:
        raise ValueError("Unexpected rotation motion")
    return dict(samples=samples, trials=total, accepted=counts, errors=errors)
