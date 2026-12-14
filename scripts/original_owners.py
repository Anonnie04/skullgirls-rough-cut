"""Check a projectile's owner pointer and flag resolution in the supplied executable."""

from original_floor import AirRecords, bits


class OwnerProbe(AirRecords):
    def __init__(self, native, definition, right, flag, child, original, incoming):
        from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_ESI
        super().__init__(native, definition, right, 0, 0, 0, 0, 0)
        self.flag = flag
        self.child = self.actor
        self.owner = self.actor + 0x2000
        self.spawner = native.entity + 0x7000
        self.incoming = native.entity + 0x8000
        native.cpu.mem_write(self.spawner, bytes(0x1800))
        native.put(self.spawner + 0x2D4, "II", self.owner, self.incoming)
        native.cpu.reg_write(UC_X86_REG_ESI, self.actor)
        native.cpu.reg_write(UC_X86_REG_EDI, self.spawner)
        native.run(0x49A412, 0x49A430)
        offset = self.actor - native.entity
        if (native.get(offset + 0x2D4, "II") != (self.owner, self.incoming)
                or native.get(offset + 0x2E4, "I")[0] != self.spawner):
            raise ValueError("Unexpected child links in the original")
        self.write_bit(32, child)
        self.write_bit(40, original)
        if incoming >= 0:
            self.actor = self.incoming
            self.write_bit(32, incoming)
            self.actor = self.child

    def write_bit(self, flags, value):
        self.dispatch([[1, False, [0, bits(value)], [0, 0], [flags, bits(self.flag)]]])

    def read_bit(self, flags):
        self.dispatch([[1, False, [flags, bits(self.flag)], [0, 0], [1, 0x63]]])
        return self.slot(0x63)

    def incoming_bit(self):
        self.actor = self.incoming
        value = self.read_bit(32)
        self.actor = self.child
        return value

    def check(self, kind, move, load):
        if kind < 3:
            # The Disappear record tests each George child's presence bits.
            end = self.fighter["moves"][5 if kind == 0 else 4]["frames"][-2]
            for part in end["variants"]:
                if self.matches(part["condition"]):
                    self.dispatch(part["script"])
            return self.read_bit(40) == 0
        if kind < 6:
            destroy = self.fighter["moves"][move]["frames"][0]["variants"][-1]
            if not destroy["destroy"] or self.matches(destroy["condition"]):
                return False
            # Replay the common End write from the item's own entity, then
            # re-evaluate the shadow's condition on the same owner.
            self.actor = self.spawner
            self.write_bit(32, 1)
            end = load("peacock")["children"][33]["moves"][2]["frames"][0]
            self.dispatch(end["script"])
            self.actor = self.child
            return self.matches(destroy["condition"])
        quake = self.fighter["moves"][move]["transitions"][-1]
        return not self.matches(quake["condition"])


def expected_keys():
    for side in (0, 1):
        for right in (0, 1):
            for kind in range(9):
                if kind < 3:
                    for mode in ((0, 1, 3) if kind == 0 else (0, 1)):
                        yield side, right, kind, mode, 50
                elif kind < 6:
                    yield side, right, kind, 1, 42
                    for mode in (0, 2):
                        for tag in (42, 95, 175):
                            yield side, right, kind, mode, tag
                else:
                    for mode in (0, 4):
                        yield side, right, kind, mode, 50


def compare_owners(native, path, load, failures):
    remaining = set(expected_keys())
    george = shadows = tears = errors = 0
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        marker, *fields = line.split()
        if marker != "OWNER":
            raise ValueError(f"Unexpected owner row {line}")
        (side, right, kind, mode, tag, handoff, move, child, original, incoming,
         released, finished, exploded, back) = map(int, fields)
        key = side, right, kind, mode, tag
        remaining.remove(key)
        if kind < 3:
            number, flag = 28 + kind, 25 + kind
            observed = child == original == 1 and handoff < released == finished
            if mode == 3:
                observed = observed and handoff < back < released
            george += 1
        elif kind < 6:
            number, flag = 32, 23
            observed = move == 4 and original == 1 and handoff < released == finished - 1
            shadows += 1
        else:
            number, flag = 34, 17
            observed = move in (2, 9) and handoff + 1 < exploded < finished and child == original == 0
            tears += 1
        definition = load("parasoul" if kind >= 6 else "peacock")["children"][number]
        actor = OwnerProbe(native, definition, right, flag, child, original, incoming)
        expected = actor.check(kind, move, load)
        retained = actor.incoming_bit()
        if not (observed and expected and (incoming < 0 or retained == incoming)):
            failures.append(dict(owner=key, observed=observed, expected=expected, incoming=incoming, retained=retained))
            errors += 1
    if remaining:
        raise ValueError(f"Missing owner cases {sorted(remaining)}")
    return dict(george=george, shadows=shadows, tears=tears, errors=errors)
