"""Run installed child actors in the paired scene, on private x86 clocks.

The W24 object banks retain precedence. This handler only intercepts a
direct spawn which the previous point fixture would otherwise reject.
"""
from copy import copy
from functools import partial
import re
import struct

from filia_reference import UnsupportedTransition, _Projectile, _Trial
from roster_animation_flags import _expressions
import roster_entities as entities

ROOTS = {
    "parasoul": (44, 45, 46, 47, 49, 50, 51, 52, 53, 54, 55),
    "peacock": (5, 20, 46, 47, 48, 49, 50, 51, 52, 54, 55, 56, 57),
    "umbrella": (49, 50, 53, 54, 55, 56, 57, 60, 62, 64, 65, 66, 67, 68, 74, 76, 81),
    "cerebella": (3, 5),
    "msfortune": (42, 45, 46, 47, 48),
    "fukua": (),
    "valentine": (19,),
    "painwheel": (30, 31, 32, 37, 38, 39, 40),
    "double": (49, 52, 80, 82),
    "squigly": (53, 75, 76),
    "eliza": (30, 32, 34, 35, 39),
    "bigband": (55,),
    "beowulf": (1, 4),
    "robofortune": (0, 1, 2, 7, 25, 28, 29, 33, 35, 36, 38, 41, 42, 43,
                    46, 48, 49, 50, 51, 52, 53, 55, 56, 57, 73),
    "annie": (11, 15, 17, 18, 22, 23, 24),
    "blackdahlia": (11, 18, 20, 27, 28, 30, 31, 34, 35, 36, 37, 38, 40, 42, 43, 45),
    "marie": (27, 30, 32, 33, 34, 35, 37, 39, 40, 41, 42, 47),
}
CHARACTERS = frozenset(ROOTS)
BASE = 0xb0000000
LIMIT = 384
TABLES = 0x70000000
TABLE_SIZE = 0x100000
_RELATIONS = (0, 1, 4, 9, 17, 25, 32, 36, 40, 48, 56, 65, 96, 129, 145, 160, 176)


def affects(case, frames, reason):
    stop = re.fullmatch(r"tick \d+, (\w+) child (\d+) in move (\d+)", reason or "")
    return bool(stop and stop[1] == case["character"] and int(stop[2]) in ROOTS.get(stop[1], ()))


def _read(actor, offset):
    return struct.unpack("<I", actor.native.cpu.mem_read(actor.actor + offset, 4))[0]


class _Pages:
    """Keep small child decks out of the full character definition banks."""
    def __init__(self, cpu):
        self._cpu = cpu
        self.mem_write, self.mem_read, self._map = cpu.mem_write, cpu.mem_read, cpu.mem_map

    def __getattr__(self, name):
        return getattr(self._cpu, name)

    def mem_map(self, base, length):
        self._map(base, TABLE_SIZE)


class _Deck(entities._Deck):
    def __init__(self, n, body, owner, index):
        mirror = copy(n)
        mirror.cpu = _Pages(n.cpu)
        base = TABLES + index*TABLE_SIZE
        # The general table class reserves 16 MiB per character. The child
        # clock needs only its own small list of records and links.
        self.bound = base + TABLE_SIZE
        super().__init__(mirror, body["moves"], owner.boxes, arena=base)
        self.native, self.fighter = n, body
        self.arguments = (None, None, "@spawn")
        self.draws = any(4 in (a[0], b[0]) or test and dest[0] == 4
                         for _, test, a, b, dest in _expressions(body))

    def allocate(self, size):
        result = super().allocate(size)
        if self.cursor > self.bound:
            raise UnsupportedTransition("child definition storage exhausted")
        return result


class _Body(entities._Child, _Projectile):
    def __init__(self, manager, carrier, spawn, slot, deck):
        self.parent, self.child = manager.owner, spawn["child"]
        self.connected, self.paused = False, 0
        self.born, self.dead, self.fresh = True, False, True
        self.registry = None
        # Reserve this slot in the same allocation layout as a W24 child.
        # Execute the initializer only after the full relation graph is live.
        super().__init__(manager, carrier, dict(spawn, script=[]),
                         (BASE-entities.ACTORS)//entities.STRIDE + slot, deck)
        n = self.native
        # 0049A260 allocates through 005A83F0 -> 00495F80, whose
        # 00491850(1) marks a live actor. 00491C30(0) creates definitions,
        # not child instances. Keep the live flag established by _Child.
        # 0049A412 binds a distinct spawner and owner. 0049A44F selects
        # the captured actor ahead of the carrier's last contact.
        contact = _read(carrier, 0x2dc) or _read(carrier, 0x2e0)
        if contact:
            n.put(self.actor + 0x2e0, "I", contact)
            root, = struct.unpack("<I", n.cpu.mem_read(contact+0x2d4, 4))
            if root:
                n.cpu.mem_write(self.actor+0x390, bytes(n.cpu.mem_read(root+0x330, 4)))
        self.set(0x7e, deck.fighter["initial"][0x7e])
        self.set(0x3e, deck.fighter["initial"][0x3e])
        self.set(5, self.support)
        self.dispatch(spawn["script"])
        # Copy the carrier's suppression state before testing whether
        # 0049A62B runs the first record without a command scan.
        from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_ESI
        n.cpu.reg_write(UC_X86_REG_EDI, carrier.actor)
        n.cpu.reg_write(UC_X86_REG_ESI, self.actor)
        n.run(0x49a5ce, 0x49a60d)
        self.fresh = bool(self.slot(0x3a))

    def select(self):
        if self.fresh:
            # 0049A62B enters the newborn clock at 00498E88. No input
            # pass has populated this actor's transition bits yet.
            self.fresh = False
            self.scan(0x499ef5, 0x49a1ec)
            if _read(self, 0x2ec) != self.tables.definitions[0] or _read(self, 0x3a4):
                self.manager.stop("unexpected initial record")
            return 0
        return super().select()

    def matches(self, condition, *, buffered=False):
        # The ordinary command packer excludes opponent and team flags.
        # Extend only the single-step script predicate form. 0048BEC0
        # selects the actual relation before the native operand read.
        steps = condition["steps"]
        if (len(steps) != 1 or condition["reject"] or
                not any(x[0] in (48, 56, 96) for e in steps[0]["tests"] for x in e[2:])):
            return super().matches(condition, buffered=buffered)
        from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_ESP
        step, = steps
        seq = step["tests"]
        n, node = self.native, self.args
        if len(seq) > 20:
            self.manager.stop("flag chain too long")
        n.put(node, "HH6I", condition["window"], condition["buffer"], condition["flags"],
              node+32, node+60, node+60, 0, 0)
        n.put(node+32, "18BHB3xI", *step["directions"], *step["buttons"], step["hold"],
              step["invert"], node+256)
        for i, (op, test, a, b, c) in enumerate(seq):
            if not test or any(x[0] not in _RELATIONS for x in (a, b, c)):
                self.manager.stop("unknown flag relation")
            addr = node+256+36*i
            n.put(addr, "9I", *a, *b, *c, 1, addr+36 if i+1 < len(seq) else 0, op)
        n.put(n.stack, "7I", n.stop, self.history, 0, self.right, self.actor, self.results, self.results+4)
        n.cpu.reg_write(UC_X86_REG_ECX, node)
        n.cpu.reg_write(UC_X86_REG_ESP, n.stack)
        n.run(0x46dc00, n.stop)
        return bool(n.cpu.reg_read(UC_X86_REG_EAX) & 255)

    def register_categories(self):
        from roster_categories import _registry, BASE as registry_base
        # One actor per lookup. The root scene registry is restored before
        # returning to the point loop. Child pointers live in its own slot.
        address = self.actor+0x7000
        raw, root, count = _registry({self.actor: self.tables.definitions})
        data = bytearray(raw)
        for offset in range(0, len(data)-3, 4):
            word, = struct.unpack_from("<I", data, offset)
            if registry_base <= word < registry_base+len(data):
                struct.pack_into("<I", data, offset, address+word-registry_base)
        if len(data) > entities.STRIDE-0x11000:
            self.manager.stop("category storage exhausted")
        self.native.cpu.mem_write(address, bytes(data))
        self.registry = struct.pack("<II", address+root-registry_base, count)

    def dispatch(self, script):
        if not script:
            return
        for op, test, a, b, c in script:
            if op in (118, 119) and a == [1, 39] and b[0] == 36:
                if self.registry is None:
                    self.register_categories()
                self.native.cpu.mem_write(0xc60314, self.registry)
                continue
            if (op >= 118 or any(q[0] not in _RELATIONS for q in (a, b, c)) or
                    (not test and c[0] in (0, 36) and op != 24)):
                raise UnsupportedTransition(f"child {self.child} scene operation {op}")
        super().dispatch(script)

    def apply_frame(self, frame, *, variant=False):
        flags = frame["flags"]
        if flags not in (0, 8):
            raise UnsupportedTransition(f"child {self.child} script mode {flags}")
        if not variant and frame["sprites"][1] == 1:
            self.pose = 1
        # 0049ADBA walks emitters before the script at 0049AE9A.
        for request in frame["spawns"]:
            self.manager.spawn(self, request)
        motion = self.native.cpu.mem_read(self.actor+0x278, 16) if flags == 8 else None
        stamp = self.stamp
        _Trial.apply_frame(self, dict(frame, flags=0, destroy=False, spawns=[]), variant=variant)
        if motion is not None:
            self.native.cpu.mem_write(self.actor+0x278, bytes(motion))
        if self.stamp != stamp:
            self.connected = False
        if frame["destroy"]:
            self.dead = True

    def sample(self, keys):
        if keys is not None:
            self.manager.stop("unexpected independent input")

    def tick_children(self):
        # Descendants use the same ordered scene queue.
        pass

    def tick(self):
        v = self.parent.viewport
        v.actor(v.rider, self.manager.side, self.x, self.y, self.right, self.fighter["camera_bounds"])
        self.set(0xd, v.edge(v.rider))
        for i, value in enumerate(v.get(v.base + 0x23c, "4f")):
            self.set((0x0f, 0x10, 0x12, 0x11)[i], value)
        self.paused = self.slot(0x34) > 0
        if self.paused:
            self.manager.scene.freeze(self, None)
            return
        if self.born and self.slot(0x3a) == 0:
            self.born = False
            return
        self.begin()
        registry = bytes(self.native.cpu.mem_read(0xc60314, 8))
        try:
            if self.registry is not None:
                self.native.cpu.mem_write(0xc60314, self.registry)
            super().tick()
        finally:
            self.native.cpu.mem_write(0xc60314, registry)
        self.born = False
        self.set(0xa0, self.x)
        self.set(0xa1, self.y+self.native.floor)


class _EarlierDraw(Exception):
    """The point consumed random values before the first random child."""


class _Objects:
    def __init__(self, scene, pair, side, bank, stream):
        self.scene, self.side, self.bank = scene, side, bank
        self.owner, self.target = pair[side], pair[1-side]
        self.name = self.owner.tables.arguments[2]
        self.created, self.live, self.stream = [], [], stream
        self.hits = self.blocks = self.updates = 0
        self.tested = False
        self.consumed = None
        self.frozen = self.served = False
        self.pending = ()

    def stop(self, text):
        raise UnsupportedTransition(f"{self.name} child {self.created[0]} in move {self.entry}: {text}")

    def spawn(self, carrier, spawn):
        index = spawn["child"]
        if index == 0xffff:
            if spawn["script"]:
                self.stop("scripted shared effect")
            return
        if not self.created:
            self.entry = self.owner.current
        slot = len(self.created)
        if slot >= LIMIT:
            self.stop("actor capacity")
        self.created.append(index)
        key = (self.name, index)
        if key not in self.bank:
            if len(self.bank) >= 768:
                self.stop("definition capacity")
            body = self.owner.fighter["children"][index]
            if any(body["entity_scripts"]):
                self.stop(f"entity callbacks on {index}")
            self.bank[key] = _Deck(self.owner.native, body, self.owner.tables, len(self.bank))
        deck = self.bank[key]
        n = self.owner.native
        if not self.stream and (deck.draws or any(4 in (t[2][0], t[3][0]) for t in spawn["script"])):
            if any(n.cpu.mem_read(0xc5efe4, 4)):
                raise _EarlierDraw
            n.put(0xc5efe4, "I", 1)
            self.stream.add("seeded")
        body = _Body(self, carrier, spawn, self.side*LIMIT + slot, deck)
        self.live.append(body)
        return body

    def frame(self, ordinary, frame, *, variant=False):
        if frame["spawns"]:
            rest = []
            table = self.owner.tables
            for spawn in frame["spawns"]:
                i = spawn["child"]
                if (i in ROOTS[self.name] and (i not in table.visual or
                        any(e[4][0] not in (1, 32) for e in spawn["script"]))):
                    self.spawn(self.owner, spawn)
                else:
                    rest.append(spawn)
            frame = dict(frame, spawns=rest)
        return ordinary(frame, variant=variant)

    def advance(self):
        live = []
        for actor in self.live:
            actor.tick()
            if not actor.dead:
                live.append(actor)
            self.updates += 1
        self.live = live

    def contacts(self):
        self.tested = True
        if not self.live:
            return
        owner, target = self.owner, self.target
        if owner.holding or target.holding:
            if any(p.hit and p.pose > 1 and p.eligible() for p in self.live):
                self.stop("attack during a linked throw")
            return
        if any(p.native.cpu.mem_read(p.actor+0x33f, 1)[0] for p in (owner, target)):
            return
        # 0058DDA7 sorts by creation ID. 0058E260 visits ordinary
        # descriptors first, then 0058E36A skips already served recipients.
        ready = [obj for obj in self.live if not obj.paused and not obj.connected
                 and obj.hit and obj.pose > 1 and obj.eligible()
                 and not obj.native.cpu.mem_read(obj.actor+0x340, 1)[0]]
        if not ready:
            return
        if target.hit or target.spike or target.ball:
            self.stop("opposing attack")
        ready.sort(key=lambda obj: obj.hit["height"] & 4)
        if (owner.hit and not self.frozen and self.consumed != owner.stamp and owner.eligible()):
            # The older point is first in its own pass. Leave its normal
            # stamp, counter and capture handling to the paired fixture.
            if owner.hit["height"] & 4:
                self.try_contacts([o for o in ready if not o.hit["height"] & 4])
                ready = [o for o in ready if o.hit["height"] & 4]
            if not self.served:
                self.pending = ready
        else:
            self.try_contacts(ready)

    def try_contacts(self, ready):
        for obj in ready:
            result = self.collide(obj)
            if result is None:
                continue
            self.served = True
            if result == "capture":
                from roster_spawn_captures import capture
                capture(self, obj)
                return
            obj.connected = True
            self.blocks += int(result)
            self.hits += int(not result)
            return

    def point_contact(self, ordinary):
        if self.served:
            return None
        result = ordinary(self.owner, self.target)
        if result is not None:
            self.consumed = self.owner.stamp
            self.served = True
        elif self.pending:
            self.try_contacts(self.pending)
        self.pending = ()
        return result

    def collide(self, obj):
        descriptor = obj.hit
        child = descriptor["child_on_hit"]
        if any([1, 0x1a] in (left, other, right)
               for _, _, left, other, right in _expressions(descriptor["scripts"])):
            from unicorn.x86_const import UC_X86_REG_EDX
            if self.target.slot(0x1b) != 1:
                self.stop("unexpected non-point recipient")
            self.target.native.cpu.reg_write(UC_X86_REG_EDX, self.target.actor)
            self.target.native.run(0x58d43c, 0x58d443)
        if child != -2:
            handler = getattr(self.scene, "_spawn_contacts", None)
            if handler is not None and handler.supports(obj, descriptor):
                return self.scene.native_contact(obj, self.target)
            # A spawn-on-hit cannot be skipped on contact. Require a
            # disjoint rectangle set and an independently rejected native call.
            attacks = self.scene.world(obj, 0)
            hurts = self.scene.world(self.target, 1)
            for top, bottom, left, right in attacks:
                for t, b, l, r in hurts:
                    if not (right < l or r < left or top < b or t < bottom):
                        self.stop(f"contact creates child {child}")
            obj.hit = dict(descriptor, child_on_hit=-2)
        try:
            result = self.scene.native_contact(obj, self.target)
            if child != -2 and result is not None:
                self.stop("unexpected post-contact request")
            return result
        finally:
            obj.hit = descriptor

    def publish(self, row):
        if self.live and not self.tested:
            # In the linked throw branch the two points don't run the
            # ordinary separation pass. The emitted actors still advance.
            previous = (self.hits, self.blocks)
            try:
                self.advance()
                self.contacts()
                if (self.hits, self.blocks) != previous:
                    self.stop("reaction during skipped separation")
            except UnsupportedTransition as exc:
                raise UnsupportedTransition(f"tick {row['tick']}, {exc}") from exc
        if self.pending:
            raise UnsupportedTransition(f"tick {row['tick']}, child waiting for point pass")
        self.frozen = self.owner.slot(0x34) > 0
        self.served = False
        prefix = "p2_" if self.side else ""
        row[prefix+"hits"] += self.hits
        row[prefix+"blocked"] += self.blocks
        self.tested = False


class _Request:
    """Snapshot a native 004A1211 request, dispatch after the x86 call returns."""
    def __init__(self, manager, source, target, index):
        self.manager, self.source, self.target, self.index = manager, source, target, index

    def capture(self, raw, position):
        return position, bytes(raw.mem_read(self.target.actor, 0x400))

    def enter(self, request):
        from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_ESI
        position, snapshot = request
        m = self.manager
        start = len(m.live)
        root = m.spawn(self.source, dict(child=self.index, x=0, y=0, flags=2, script=[]))
        n = root.native
        n.put(n.entity+0x2fc, "ii", 0, 0)
        n.put(n.stack+0x10, "ii", *position)
        n.cpu.reg_write(UC_X86_REG_ESI, n.entity)
        n.cpu.reg_write(UC_X86_REG_EBP, n.stack)
        n.run(0x49a3d4, 0x49a406)
        x, y = n.get(0x328, "ff")
        root.x, root.y, root.support = x, y-n.floor, int(y <= n.floor)
        saved = n.entity + 0x6000
        n.cpu.mem_write(saved, snapshot)
        cursor = start
        while cursor < len(m.live):
            b = m.live[cursor]
            n.put(b.actor+0x2e0, "I", saved)
            b.enemy_x = m.owner.enemy_x
            if b.slot(0x3a):
                b.born = False
                b.animate()
            cursor += 1
        for b in m.live[start:]:
            n.put(b.actor+0x2e0, "I", self.target.actor)
        m.live = [b for b in m.live if not b.dead]


class _Contacts:
    """Install only known hit-time requests from the newly measured paths."""
    children = {"blackdahlia": (49, 51, 52), "marie": (43, 44, 45),
                "umbrella": (74, 75), "robofortune": (30,)}
    points = {"annie": (217,), "robofortune": (190,), "blackdahlia": (123,)}

    def __init__(self, previous):
        self.previous = previous

    def weight(self, source, frame):
        return self.previous.weight(source, frame)

    def supports(self, source, hit):
        return ((isinstance(source, _Body) and
                 hit["child_on_hit"] in self.children.get(source.manager.name, ())) or
                bool(self.previous and self.previous.supports(source, hit)))

    def prepare(self, source, target, hit):
        if self.previous and self.previous.supports(source, hit):
            return self.previous.prepare(source, target, hit)
        if isinstance(source, _Body) and self.supports(source, hit):
            return _Request(source.manager, source, target, hit["child_on_hit"])
        if (not isinstance(source, _Projectile) and hasattr(source, "tables")
                and source.tables.arguments[2] == "fukua" and source.current == 180
                and hit["child_on_hit"] == -2 and hit["hit_flags"] & 4):
            return _Request(None, source, target, -2)
        # A seeded replay for the later Gigan Punch can change the s.HK
        # variant while the heavy kick button is still held. No earlier
        # child need exist yet. Keep the native category checks installed
        # and reject contact before the recipient's 0x81 writes could run.
        if (hasattr(source, "spawn_objects") and source.spawn_objects.name == "marie"
                and source.current == 117 and hit["child_on_hit"] == -2 and hit["hit_flags"] == 7):
            m = source.spawn_objects
            attacks, hurts = m.scene.world(source, 0), m.scene.world(target, 1)
            if not attacks or not hurts or not all(
                    top < b or t < bottom or right < l or r < left
                    for top, bottom, left, right in attacks for t, b, l, r in hurts):
                raise UnsupportedTransition("Marie s.HK conditional contact")
            return _Request(m, source, target, -2)
        if hasattr(source, "spawn_objects") and source.spawn_objects.created:
            m = source.spawn_objects
            if source.current in self.points.get(m.name, ()) and hit["child_on_hit"] == -2:
                return _Request(m, source, target, -2)
        return None


def configure(oracle):
    scene = oracle.collision
    scene._spawn_contacts = _Contacts(getattr(scene, "_spawn_contacts", None))
    create, separate, replay = scene.participants, scene.separate, scene.replay
    ordinary_contact = scene.native_contact
    ordinary_case = oracle.run_case
    seeded = False

    def run_case(case):
        nonlocal seeded
        # Some point scripts consume random values before emitting a
        # random child. Repeat from reset with the paired scene seed in
        # that case, never rewind at birth or read an expected move ID.
        prefix = []
        try:
            for row in ordinary_case(case):
                prefix.append(row)
                yield row
        except _EarlierDraw:
            seeded = True
            for index, row in enumerate(ordinary_case(case)):
                if index >= len(prefix):
                    yield row
                elif row != prefix[index]:
                    raise RuntimeError(f"paired seed changed earlier tick {index}")
        finally:
            seeded = False
    allocated = False
    bank = {}
    active = []

    def participants(*args):
        nonlocal allocated, active
        pair = create(*args)
        active, stream = [], set()
        if seeded:
            scene.native.put(0xc5efe4, "I", 1)
            stream.add("seeded")
        for side, point in enumerate(pair):
            if point.tables.arguments[2] not in CHARACTERS:
                continue
            if not allocated:
                scene.native.cpu.mem_map(BASE, entities.STRIDE*2*LIMIT)
                allocated = True
            if hasattr(point, "paired_children"):
                stream = point.paired_children.stream
                if seeded:
                    stream.add("seeded")
            obj = _Objects(scene, pair, side, bank, stream)
            point.spawn_objects = obj
            point.apply_frame = partial(obj.frame, point.apply_frame)
            active.append(obj)
        oracle.spawn_scene = active
        return pair

    def resolve(first, second):
        separate(first, second)
        for manager in active:
            if manager.live:
                manager.advance()
        for manager in active:
            manager.contacts()

    def contact(source, target):
        manager = getattr(source, "spawn_objects", None)
        if manager is not None and manager.owner is source and manager.target is target:
            return manager.point_contact(ordinary_contact)
        return ordinary_contact(source, target)

    def paired(*args, **kwargs):
        for row in replay(*args, **kwargs):
            for manager in active:
                manager.publish(row)
            yield row

    scene.participants, scene.separate, scene.replay = participants, resolve, paired
    scene.native_contact = contact
    oracle.run_case = run_case
