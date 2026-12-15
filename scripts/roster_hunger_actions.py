"""Trace Umbrella's input-driven taunt, held loop and missed Bite with Hunger active."""

import sys
from filia_inventory import mirror
from filia_reference import _Projectile, _Viewport
from roster_hunger import Manager, check as compare_manager, run


class ActiveManager(Manager):
    # Use the same complete clock block as _Trial to avoid splitting an
    # already translated x86 block at a different end address.
    clock = _Projectile.clock

    def __init__(self, *args):
        super().__init__(*args)
        self.scene = args[0].collision
        self.first = True
        self.view = _Viewport(self.owner)
        for point in (self.owner, self.opponent):
            point.viewport = self.view
            point.body = self.scene.body(point)
        self.owner.native.put(self.owner.actor + 0x343, "b", -1)

    def update(self, key):
        from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
        p = self.owner
        q = self.opponent
        a, b = (p, q) if p.slot(0x19) == 1 else (q, p)
        self.view.pair(a, b, self.first)
        self.first = False
        p.enemy_x, q.enemy_x = q.x, p.x
        if a is q:
            q.advance(0)
        p.begin()
        p.sample(key)
        # OriginalRotation.step uses this routine to publish slot 0x23.
        # The input history contains the edge sample just written above.
        cpu = p.native.cpu
        p.native.put(p.native.stack, "II", p.native.stop, 1)
        cpu.reg_write(UC_X86_REG_ECX, p.actor)
        cpu.reg_write(UC_X86_REG_ESP, p.native.stack)
        p.native.run(0x4A3810, p.native.stop)
        p.advance(None)
        if b is q:
            q.advance(0)
        self.scene.separate(a, b)
        if p.eligible():
            # The Bite descriptor can dispatch a capture on contact.
            # Require positive separation of every native attack/hurt
            # pair, including the tick on which the descriptor changes.
            for top, bottom, left, right in self.scene.world(p, 0):
                for t, b, l, r in self.scene.world(q, 1):
                    if not (top < b or t < bottom or right < l or r < left):
                        raise ValueError("Original reached the opponent in an isolated resource probe")
        return self.advance_tick()


def trials():
    for side in (0, 1):
        for right in (0, 1):
            for gauge in (0, 444, 810, 1000):
                for label, command, total in (("taunt", [2, 4, 1, 152], 100),
                                               ("held", [2, 6, 4, 5, 1, 9, 152] + [144] * 70, 137),
                                               ("bite-miss", [4, 6, 18], 90)):
                    masks = [0] * 4 + command
                    masks.extend([0] * (total - len(masks)))
                    if not right:
                        masks = [mirror(key) for key in masks]
                    name = f"{label}.p{side + 1}.{'r' if right else 'l'}.{gauge}"
                    yield name, side, right, gauge, 0, len(masks), *masks


def generate(oracle, rows):
    result = {}
    for name, side, right, gauge, teeth, count, *masks in rows:
        manager = ActiveManager(oracle, side, right, gauge, teeth)
        result[name] = [manager.update(mask) for mask in masks]
    return result


def check(item, expected, host):
    moves = [r[0] for r in expected]
    bite = item[0].startswith("bite-miss")
    starving = item[3] == 1000
    # The starving branch enters 257 during the immediate command
    # rescan, before the normal taunt has a visible record.
    required = {226} if bite else {257} if starving else {253, 255, 256}
    if not required.issubset(moves) or moves[-1] != 21:
        raise ValueError(f"Unreached command or recovery in {item[0]}: {sorted(set(moves))}")
    if item[0].startswith("held") and not starving and moves.count(255) < 30:
        raise ValueError(f"Taunt loop ended early in {item[0]}")
    if starving and not bite and expected[-1][2] >= expected[0][2]:
        raise ValueError(f"Expected a meal at the end of {item[0]}")
    result = compare_manager(item[:6], expected, host)
    result["path"] = [[i, m] for i, m in enumerate(moves) if not i or m != moves[i - 1]]
    return result


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:], __doc__, __file__, "--active-hunger-trace", list(trials()), generate, check))
