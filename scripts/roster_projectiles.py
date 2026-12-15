"""Native summons for paired Parasoul and Peacock point replays."""

from copy import copy
from functools import partial
import re

from filia_reference import UnsupportedTransition, _Projectile
from original_floor import AirRecords
from parasoul_projectiles import BIKE_BANK, Bike
from peacock_projectiles import Shot
from roster_visuals import _disjoint


# Keep these pairs explicit. Reusing a child from a tag or an assist can
# require a different owner context even when its animation is identical.
SPAWNS = {
    "parasoul": {(189, 33), (193, 33), (197, 33), (201, 33), (205, 33), (209, 33),
                 (210, 32), (211, 32), (212, 32), (224, 60)},
    "peacock": {(140, 8), (125, 9), (142, 17), (167, 22), (168, 22), (169, 22),
                (190, 28), (194, 29), (198, 30), (178, 32)},
}
CHARACTERS = frozenset(SPAWNS)
_BASE = 0x18000000
_STRIDE = 0x20000
_COUNT = 10  # Shadow, weight, then eight bouncing balls.
_ZERO = bytes(_STRIDE)
_FIRST = (_BASE - BIKE_BANK) // _STRIDE


def affects(case, frames, reason):
    """A cached trace changes only at one of the previously refused spawns."""
    match = re.fullmatch(r"tick \d+, (parasoul|peacock) child (\d+) in move (\d+)", reason or "")
    return bool(match and case["character"] == match[1]
                and (int(match[3]), int(match[2])) in SPAWNS[match[1]])


class _Tear(Shot):
    """Toss arc followed by the separate, persistent air or ground tear."""

    def __init__(self, point, spawn, ordinal, batch):
        self.batch = batch
        super().__init__(point, spawn, ordinal)

    def apply(self, expressions):
        # The three palette-channel lookups in StartState target visual
        # slots only. Player ownership and the tear counters remain live.
        self.dispatch([op for op in expressions if op[0] != 27])

    def enter(self, index):
        if self.child == 34 and index not in (0, 1, 2, 3, 6, 7, 8, 9, 10, 12, 13, 14):
            raise UnsupportedTransition(f"external tear ignition in move {index}")
        super().enter(index)

    def clock(self):
        # SpawnBranch is a one-record immediate dispatcher. Choose its
        # successor using the original predicate and the actual spawn flag.
        if self.child in (32, 34) and self.current == 1 and self.previous:
            for link in self.move["transitions"]:
                if self.matches(link["condition"]):
                    self.enter(link["target"])
                    break
        return _Projectile.clock(self)

    def run_record(self, index):
        self.set(0x96, 0)
        self.selected.clear()
        super().run_record(index)
        if ((self.child == 33 and self.current in (2, 5) and index == 0)
                or (self.child == 32 and self.current == 7 and index == 1)):
            spawn, = self.move["frames"][index]["spawns"]
            if spawn["child"] != 34:
                raise UnsupportedTransition("unrecognized settled tear")
            self.batch.spawn(self.parent.side, spawn, self)


class _Shadow(Shot):
    """Let the installed shadow publish the item charge before the next marker."""

    def __init__(self, point, spawn, ordinal, batch):
        self.batch = batch
        super().__init__(point, spawn, ordinal)

    def run_record(self, index):
        self.selected.clear()
        AirRecords.run_record(self, index)
        frame = self.move["frames"][index]
        for part in (frame, *frame["variants"]):
            if "condition" in part and id(part["condition"]) not in self.selected:
                continue
            if part["hit"]:
                raise UnsupportedTransition("attack on the shadow")
            if part["destroy"]:
                self.alive = False
            for spawn in part["spawns"]:
                if self.current != 3 or spawn["child"] != 33:
                    raise UnsupportedTransition("unrecognized item branch")
                self.batch.spawn(self.parent.side, spawn, self)


class _Drop(Shot):
    def run_record(self, index):
        self.selected.clear()
        frame = self.move["frames"][index]
        extension = getattr(self.batch.scene, "_spawn_contacts", None)
        weight = self.current == 55 and index == 4 and extension is not None
        if weight:
            extension.weight(self, frame)
        super().run_record(index)
        for part in (frame, *frame["variants"]):
            if "condition" in part and id(part["condition"]) not in self.selected:
                continue
            for spawn in part["spawns"]:
                if weight and part is frame and spawn["child"] == 39:
                    continue
                if spawn["child"] not in self.parent.tables.visual:
                    raise UnsupportedTransition(f"nested item child {spawn['child']}")


class _Avery(Shot):
    """j.HK's secondary tracker tests the initiating actor's Land category."""

    def __init__(self, point, spawn, ordinal, batch):
        self.batch = batch
        super().__init__(point, spawn, ordinal)

    def enter(self, index):
        super().enter(index)
        tags = self.move["categories"]
        start = self.definition + 0xC00
        end = start + 4 * len(tags)
        self.native.put(self.definition + 0x20, "3I", start, end, end)
        if tags:
            self.native.put(start, f"{len(tags)}I", *tags)

    def run_record(self, index):
        self.selected.clear()
        super().run_record(index)
        if self.current == 0 and index == 0:
            spawn, = self.move["frames"][0]["spawns"]
            if spawn["child"] != 18:
                raise UnsupportedTransition("unrecognized j.HK tracker")
            self.batch.spawn(self.parent.side, spawn, self)


class _Batch:
    """One scene, populated from actual record dispatches by either point."""

    def __init__(self, scene, pair, observe):
        self.scene, self.pair, self.observe = scene, pair, observe
        self.owner = None
        self.objects = []
        self.consumed = [None, None]
        self.seeded = False
        self.hits = self.blocks = 0
        self.advanced = self.tested = False
        for side, point in enumerate(pair):
            if point.tables.arguments[2] in CHARACTERS:
                point.side = side
                point.apply_frame = partial(self.frame, side, point.apply_frame)
                point.tick_children = partial(self.advance, side, point.tick_children)

    def frame(self, side, ordinary, frame, *, variant=False):
        point = self.pair[side]
        accepted = SPAWNS[point.tables.arguments[2]]
        if frame["spawns"]:
            rest = []
            for spawn in frame["spawns"]:
                if (point.current, spawn["child"]) not in accepted:
                    rest.append(spawn)
                    continue
                self.spawn(side, spawn)
            frame = dict(frame, spawns=rest)
        return ordinary(frame, variant=variant)

    def spawn(self, side, spawn, spawner=None):
        point = self.pair[side]
        if self.owner is not None and self.owner != side:
            raise UnsupportedTransition("opposing projectile timelines")
        if len(self.objects) >= _COUNT:
            raise UnsupportedTransition("projectile actor limit")
        self.owner = side
        kind = spawn["child"]
        # Bike reserves a private actor, record clock, collision data and
        # expression bank per ordinal. Keep these above every roster table.
        ordinal = len(self.objects)
        point.native.cpu.mem_write(_BASE + ordinal * _STRIDE, _ZERO)
        if spawner is not None:
            point = copy(point)
            point.x, point.y = spawner.x, spawner.y
            point.sign, point.right = spawner.sign, spawner.right
        # Install the immediate parent pointer before 91/B0 operands on
        # the spawn script read it. The point remains the team owner.
        start = dict(spawn, script=[]) if spawner is not None else spawn
        if point.tables.arguments[2] == "peacock":
            if kind in (22, 33) and not self.seeded:
                # filia-trace --roster seeds the shared scene stream with
                # one. The base oracle starts at zero. Only initialize a
                # previously untouched stream for a measured RNG user.
                if any(point.native.cpu.mem_read(0xC5EFE4, 4)):
                    raise UnsupportedTransition("prior draws before Peacock projectile")
                point.native.put(0xC5EFE4, "I", 1)
                self.seeded = True
            if kind == 17:
                child = _Avery(point, start, _FIRST + ordinal, self)
            elif kind == 32:
                child = _Shadow(point, start, _FIRST + ordinal, self)
            else:
                cls = _Drop if kind == 33 else Shot
                child = cls(point, start, _FIRST + ordinal)
                if kind == 33:
                    child.batch = self
        elif kind == 60:
            child = Bike(point, start, _FIRST + ordinal)
        else:
            child = _Tear(point, start, _FIRST + ordinal, self)
        if spawner is not None:
            point.native.put(child.actor + 0x2E4, "I", spawner.actor)
            child.dispatch(spawn["script"])
        self.objects.append(child)

    def advance(self, side, ordinary):
        ordinary()
        if side != self.owner:
            return
        point = self.pair[side]
        # The scene sees an actor appended on the current scan. Iterating
        # the live list also runs the settled tear's first record this tick.
        for child in self.objects:
            if child.alive:
                child.parent.enemy_x = point.enemy_x
                child.advance_bike(point.viewport)
        self.advanced = True

    def contacts(self):
        self.tested = True
        if self.owner is None:
            return
        source, target = self.pair[self.owner], self.pair[1 - self.owner]
        for child in self.objects:
            if not child.alive:
                continue
            if not self.advanced:
                raise UnsupportedTransition("paused owner with live projectile")
            if target.ball or target.spike or target.hit:
                raise UnsupportedTransition("opposing attack against a live projectile")
            if not child.hit or child.connected:
                continue
            if source.holding or target.holding or (source.hit and source.stamp != self.consumed[self.owner]):
                raise UnsupportedTransition("concurrent point and projectile attack")
            if any(p.native.cpu.mem_read(p.actor + 0x33F, 1)[0] for p in self.pair):
                raise UnsupportedTransition("projectile contact during a flash")
            if child.hit["child_on_hit"] == 66 and isinstance(child, _Tear):
                # Preserve the original disjoint scan, including the hit
                # flags and reserve number. Only overlap needs a manager.
                if _disjoint(self.scene, child, target):
                    original = child.hit
                    try:
                        child.hit = dict(original, child_on_hit=-2)
                        if self.scene.native_contact(child, target) is not None:
                            raise UnsupportedTransition("unexpected ignited tear contact")
                    finally:
                        child.hit = original
                    continue
                if getattr(self.scene, "_spawn_contacts", None) is None:
                    raise UnsupportedTransition("live tear contact requires child 66")
            result = self.scene.native_contact(child, target)
            if result is None:
                continue
            if result == "capture":
                raise UnsupportedTransition("projectile capture")
            if isinstance(child, Shot):
                child.pause = int(child.slot(0x34))
            self.hits += int(not result)
            self.blocks += int(result)
            child.connected = True

    def publish(self, row):
        if not self.tested and any(c.alive for c in self.objects):
            raise UnsupportedTransition(f"tick {row['tick']}, capture during projectile flight")
        if self.owner is not None:
            prefix = "p2_" if self.owner else ""
            row[prefix + "hits"] += self.hits
            row[prefix + "blocked"] += self.blocks
            if self.observe is not None:
                self.observe(row["tick"], self.owner, [c.observe() for c in self.objects if c.alive])
        self.advanced = self.tested = False


def configure(oracle, *, observe=None):
    """Attach after the shared roster adapters. No process-wide hooks."""
    scene = oracle.collision
    if hasattr(scene, "_roster_projectiles"):
        if observe is not None:
            scene._roster_projectiles = observe
        return
    scene._roster_projectiles = observe
    create, separate, replay = scene.participants, scene.separate, scene.replay
    contact = scene.native_contact
    allocated = False
    batch = None

    def participants(*args):
        nonlocal allocated, batch
        pair = create(*args)
        if any(p.tables.arguments[2] in CHARACTERS for p in pair):
            if not allocated:
                scene.native.cpu.mem_map(_BASE, _COUNT * _STRIDE)
                allocated = True
            batch = _Batch(scene, pair, scene._roster_projectiles)
        else:
            batch = None
        return pair

    def resolve(first, second):
        separate(first, second)
        if batch is not None:
            batch.contacts()

    def record_contact(source, target):
        result = contact(source, target)
        # A jump kick descriptor can remain installed during hitstop.
        # The point contact loop will not submit a consumed stamp twice.
        if batch is not None and result is not None and not isinstance(source, _Projectile):
            for side, actor in enumerate(batch.pair):
                if actor is source:
                    batch.consumed[side] = source.stamp
        return result

    def paired(*args, **kwargs):
        for row in replay(*args, **kwargs):
            if batch is not None:
                batch.publish(row)
            yield row

    scene.participants = participants
    scene.separate = resolve
    scene.native_contact = record_contact
    scene.replay = paired
