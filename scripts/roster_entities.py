"""Execute bounded non-striking spawn trees in the paired x86 point fixture.

The point trace measures the consequences on both fighters. Rendered pixels
and child trajectory equality require their own observer. Never classify a
child by its first sprite alone: a later clip or nested spawn can hit.
"""
from copy import copy
from functools import partial

from filia_reference import UnsupportedTransition, _Tables, _Trial
from original_commands import install_condition
from original_floor import AirRecords
from original_toss import spawn_at
from roster_animation_flags import _expressions, _parts


# Candidate roots, subject to a fresh audit of the complete child graph.
ROOTS = {
    "parasoul": (42, 48), "peacock": (14, 19),
    "msfortune": (14, 55), "valentine": (13, 33), "squigly": (25, 62),
    "bigband": (27, 28, 29),
    "fukua": (8, 17, 22), "eliza": (22, 23, 42), "beowulf": (9,),
    "annie": (4, 7, 13, 14), "marie": (6, 12, 19, 22, 24),
    "blackdahlia": (15,), "umbrella": (47,),
}
CHARACTERS = frozenset(ROOTS)
ACTORS = 0x1a000000  # Separate from the category registry and projectile pool.
STRIDE = 0x20000
LIMIT = 48
_CLEAR = bytes(STRIDE)


def affects(case, frames, reason):
    slug = case["character"]
    return bool(reason) and any(f"{slug} child {index} in move " in reason
                                for index in ROOTS.get(slug, ()))


def _audit(table, index):
    # Follow cycles without treating a self-emitter as automatically safe.
    deck, seen, todo = table.fighter["children"], set(), [index]
    while todo:
        child = todo.pop()
        if child in seen:
            continue
        if not 0 <= child < len(deck):
            return False
        seen.add(child)
        body = deck[child]
        if any(body["entity_scripts"]):
            return False
        for part in _parts(body["moves"]):
            pose = part.get("sprites", [0, 0])[1]
            if part["hit"] or part["flags"] or (pose > 1 and any(table.boxes[pose-1])):
                return False
            todo.extend(spawn["child"] for spawn in part["spawns"])
        for op, test, left, right, dest in _expressions(body):
            # Restrict writes to the emitter, its parent and spawner.
            # Neither a victim nor a last contact is available here.
            if op >= 0x76 or not test and dest[0] not in (1, 9, 32, 40, 145, 176):
                return False
            if any(arg[0] not in (0, 1, 4, 9, 17, 32, 36, 40, 145, 176)
                   for arg in ((left, right, dest) if test else (left, right))):
                return False
    return True


def _install(native, node, condition):
    # The normal packer deliberately excludes the spawner's bit bank.
    # Use the same record layout for 0xb0 and the native condition reader.
    if not any(t[2][0] in (4, 0xb0) or t[4][0] in (4, 0xb0)
               for step in condition["steps"] for t in step["tests"]):
        return install_condition(native.cpu, node, condition, buffered=True)
    if len(condition["steps"]) != 1 or condition["reject"]:
        raise UnsupportedTransition("compound spawner predicate")
    step, = condition["steps"]
    if len(step["tests"]) > 20:
        raise UnsupportedTransition("long spawner predicate")
    native.put(node, "HH6I", condition["window"], condition["buffer"], condition["flags"],
               node+32, node+60, node+60, 0, 0)
    native.put(node+32, "18BHB3xI", *step["directions"], *step["buttons"], step["hold"],
               step["invert"], node+256)
    for i, (op, test, left, other, dest) in enumerate(step["tests"]):
        if not test:
            raise UnsupportedTransition("invalid spawner predicate")
        addr = node+256+36*i
        native.put(addr, "9I", *left, *other, *dest, 1,
                   addr+36 if i+1 < len(step["tests"]) else 0, op)


class _Deck(_Tables):
    def prepare(self, index):
        if index not in self.ready:
            rows = self.moves[index]["transitions"]
            links = self.allocate(len(rows) * 4)
            targets = self.allocate(len(rows) * 4)
            for i, row in enumerate(rows):
                node = self.allocate(1024)
                _install(self.native, node, row["condition"])
                self.native.put(links+4*i, "I", node)
                self.native.put(targets+4*i, "I", self.definitions[row["target"]])
            self.native.put(self.definitions[index]+2, "HII", len(rows), targets, links)
            self.ready.add(index)
        return self.definitions[index]


class _Despawn(Exception):
    pass


class _Child(_Trial):
    def __init__(self, manager, carrier, spawn, slot, tables):
        self.manager = manager
        self.index = spawn["child"]
        self.carrier = carrier
        self.owner = owner = manager.owner
        native = copy(owner.native)
        native.entity = ACTORS + slot * STRIDE
        native.cpu.mem_write(native.entity, _CLEAR)
        x, y = spawn_at(native, carrier.right, spawn, carrier.x, carrier.y,
                        carrier.slot(0xa4), carrier.slot(0xa5))
        AirRecords.__init__(self, native, tables.fighter, carrier.right, 0, x, y, 0, 0)
        self.tables = tables
        self.x, self.y = x, y
        self.previous_carrier = carrier.x, carrier.y
        self.paired, self.holding, self.pending = True, None, (0, 0)
        self.current, self.move, self.pose = 0, tables.moves[0], 1
        self.hit = self.incoming = None
        self.support = int(y <= 0)
        self.stamp = 0
        self.history = owner.history
        self.set(0x19, owner.slot(0x19))
        self.set(0x1b, 0)
        self.set(0x27, 0)
        self.set(0xa1, y+native.floor)
        native.put(self.actor+0x2d0, "B", 1)
        native.put(self.actor+0x2d4, "I", owner.actor)
        native.cpu.mem_write(self.actor+0x2d8, bytes(native.cpu.mem_read(owner.actor+0x2d8, 4)))
        native.put(self.actor+0x2e4, "I", carrier.actor)
        native.put(self.actor+0x2ec, "I", tables.prepare(0))
        native.put(self.actor+0x1400+0x2ec, "I", tables.index)
        native.put(self.actor+0x1400+0x360, "4i", *tables.fighter["camera_bounds"])
        native.put(self.actor+0x394, "I", self.actor+0x800)
        native.put(self.actor+0x3a4, "ii", -1, 0)
        native.cpu.mem_write(self.actor+0x3b4, bytes(native.cpu.mem_read(owner.actor+0x3b4, 16)))
        for op, test, left, other, dest in spawn["script"]:
            if (op >= 0x76 or test or dest[0] not in (1, 9, 32, 40, 145, 176)
                    or any(arg[0] not in (0, 1, 4, 9, 17, 32, 36, 40, 145, 176) for arg in (left, other))):
                raise UnsupportedTransition("unmodeled child initializer")
        self.dispatch(spawn["script"])

    def matches(self, condition, *, buffered=False):
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP
        n = self.native
        _install(n, self.args, condition)
        n.put(n.stack, "7I", n.stop, self.history, 0, self.right, self.actor, self.results, self.results+4)
        n.cpu.reg_write(UC_X86_REG_ECX, self.args)
        n.cpu.reg_write(UC_X86_REG_ESP, n.stack)
        n.run(0x46dc00, n.stop)
        return bool(n.cpu.reg_read(UC_X86_REG_EAX) & 255)

    def apply_frame(self, frame, *, variant=False):
        if frame["hit"] or frame["flags"]:
            raise UnsupportedTransition("interactive child record")
        if not variant and frame["sprites"][1] == 1:
            self.pose = 1
        for spawn in frame["spawns"]:
            self.manager.spawn(self, spawn)
        if frame["destroy"]:
            self.dispatch(frame["script"])
            raise _Despawn
        super().apply_frame(dict(frame, spawns=[]), variant=variant)

    def tick(self):
        from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_XMM4
        n = self.native
        self.enemy_x = self.owner.enemy_x
        self.set(0x96, 0)
        if self.slot(0x39) == 1:
            self.x += self.carrier.x - self.previous_carrier[0]
            self.y += self.carrier.y - self.previous_carrier[1]
        self.previous_carrier = self.carrier.x, self.carrier.y
        self.animate()
        n.cpu.reg_write(UC_X86_REG_ESI, self.actor)
        n.cpu.reg_write(UC_X86_REG_XMM4, 0)
        n.run(0x49b931, 0x49ba07)
        self.x, self.y, vx, vy, self.support = n.step(
            self.x, self.y, self.slot(0x9e), self.slot(0x9f), self.slot(0x8e), self.support,
            self.slot(0x36), self.slot(0x37), self.slot(0x3b), self.sign,
            (self.slot(0xca), self.slot(0xcb)), collide=bool(self.slot(0xa2)))
        self.set(0x9e, vx)
        self.set(0x9f, vy)


class _Manager:
    def __init__(self, owner, side, decks, stream):
        self.owner, self.side, self.decks = owner, side, decks
        self.stream = stream
        self.children = []
        self.created = []
        self.updates = 0

    def spawn(self, carrier, spawn):
        owner = self.owner
        if len(self.created) >= LIMIT:
            raise UnsupportedTransition("child allocation bound")
        i = spawn["child"]
        key = (owner.tables.arguments[2], i)
        if key not in self.decks:
            child = owner.fighter["children"][i]
            table = _Deck(owner.native, child["moves"], owner.tables.boxes,
                          arena=0x20000000 + len(self.decks)*0x1000000)
            table.fighter = child
            table.draws = any(4 in (a[0], b[0]) or test and dest[0] == 4
                              for _, test, a, b, dest in _expressions(child))
            self.decks[key] = table
        # Paired host reset seeds the shared scene with 1. Only switch
        # before a first draw. Never discard the result of an earlier one.
        if not self.stream and (self.decks[key].draws or
                                any(4 in (t[2][0], t[3][0]) for t in spawn["script"])):
            if any(owner.native.cpu.mem_read(0xc5efe4, 4)):
                raise UnsupportedTransition("earlier random draw before child initialization")
            owner.native.put(0xc5efe4, "I", 1)
            self.stream.add("seeded")
        slot = self.side*LIMIT + len(self.created)
        body = _Child(self, carrier, spawn, slot, self.decks[key])
        self.children.append(body)
        self.created.append(i)

    def frame(self, ordinary, frame, *, variant=False):
        if frame["spawns"]:
            remaining = []
            for spawn in frame["spawns"]:
                table = self.owner.tables
                if (spawn["child"] in table.paired_children and
                        (spawn["child"] not in table.visual or
                         any(e[4][0] not in (1, 32) for e in spawn["script"]))):
                    self.spawn(self.owner, spawn)
                else:
                    remaining.append(spawn)
            frame = dict(frame, spawns=remaining)
        return ordinary(frame, variant=variant)

    def tick(self, ordinary):
        ordinary()
        # Newly emitted children are eligible for their first update in
        # the same pass. Keep slots stable for descendants after despawn.
        live = []
        for child in self.children:
            try:
                child.tick()
                live.append(child)
            except _Despawn:
                pass
            self.updates += 1
        self.children = live


def configure(oracle):
    create = oracle.collision.participants
    decks = {}
    allocated = False

    def participants(*args):
        nonlocal allocated
        pair = create(*args)
        oracle.paired_children = []
        stream = set()
        for side, owner in enumerate(pair):
            table = owner.tables
            name = table.arguments[2]
            if name not in CHARACTERS:
                continue
            if not allocated:
                oracle.native.cpu.mem_map(ACTORS, STRIDE * LIMIT * 2)
                allocated = True
            if not hasattr(table, "paired_children"):
                table.paired_children = {i for i in ROOTS[name] if _audit(table, i)}
            manager = _Manager(owner, side, decks, stream)
            oracle.paired_children.append(manager)
            owner.paired_children = manager
            owner.apply_frame = partial(manager.frame, owner.apply_frame)
            owner.tick_children = partial(manager.tick, owner.tick_children)
        return pair

    oracle.collision.participants = participants
