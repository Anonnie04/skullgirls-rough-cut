"""Run authored mirror entrances through independent x86 body and prop clocks."""

from copy import copy
import struct

from filia_reference import UnsupportedTransition, _Throw
import roster_anchors
from roster_entities import _Child, _Deck
from original_camera import OriginalCamera
from original_toss import spawn_at
from roster_umbrella_intro import Clip, Despawn, scene as umbrella_scene

FIELDS = (
    "move",
    "record",
    "left",
    "pose",
    "x",
    "y",
    "right",
    "scale_x",
    "scale_y",
    "opacity",
    "signal",
    "cursor",
    "local_x",
    "vy",
)
SLOTS = (0xA4, 0xA5, 0xA6, 0x87, 0x8B, 0x9E, 0x9F)
UMBRELLA = ("move", "record", "left", "pose", "x", "y", "right", "scale_x")


def entries(table):
    names = [m for m in table.moves if m["name"].startswith("Intro_")]
    return [m for m in names if m["name"].endswith("_ForReal")] or [
        m for m in names if "_" not in m["name"][6:]
    ]


class Actor(Clip):
    # Include spawner flags and randomized one-step frame predicates.
    matches = _Child.matches

    def advance(self, keys):
        # No intro frame in this fixture may install a hit. The combat
        # whiff guard on an unopposed attack is not a stage boundary for
        # the flying props or an entrance from behind the camera.
        from unicorn.x86_const import UC_X86_REG_ESI, UC_X86_REG_XMM4

        self.begin()
        self.sample(keys)
        n = self.native
        self.set(5, self.support)
        self.threat = False
        if int(self.enemy_x) != int(self.x):
            self.set(0x17, 1 if int(self.enemy_x) > int(self.x) else -1)
        n.put(self.actor + 0x2F4, "ff", self.x, self.y + n.floor)
        n.put(self.actor + 0x328, "ff", 0, 0)
        self.set(0x14, abs(self.enemy_x - self.x))
        # 00498e82..00498ed1 admits one pass and 500 further rescans.
        for _ in range(501):
            self.set(0xA0, self.x)
            self.set(0xA1, self.y + n.floor)
            last = self.current
            old, left = struct.unpack("<ii", n.cpu.mem_read(self.actor + 0x3A4, 8))
            record = self.select()
            self.repeat = last == self.current and old == record and left > 1
            self.apply_record(record)
            if not self.slot(0x3A):
                break
        else:
            raise UnsupportedTransition(f"exhausted 501 marker passes in {self.move['name']}")
        n.cpu.reg_write(UC_X86_REG_ESI, self.actor)
        n.cpu.reg_write(UC_X86_REG_XMM4, 0)
        n.run(0x49B931, 0x49BA07)
        self.x, self.y, vx, vy, self.support = n.step(
            self.x,
            self.y,
            self.slot(0x9E),
            self.slot(0x9F),
            self.slot(0x8E),
            self.support,
            self.slot(0x36),
            self.slot(0x37),
            self.slot(0x3B),
            self.sign,
            (self.slot(0xCA), self.slot(0xCB)),
            collide=bool(self.slot(0xA2)),
        )
        self.set(0x9E, vx)
        self.set(0x9F, vy)

    def dispatch(self, script):
        if any(e[0] >= 0x76 for e in script):
            raise UnsupportedTransition(f"scene callback in {self.move['name']}")
        super().dispatch(script)

    def apply_frame(self, frame, *, variant=False):
        if frame.get("hit"):
            raise UnsupportedTransition(f"active hit in {self.move['name']}")
        # Object creation is local to this marker. A later marker
        # can change the spawner's scale, timer or velocity.
        for request in frame["spawns"]:
            self.emit(self, request)
        frame = dict(frame, spawns=[])
        if frame["destroy"]:
            self.dispatch(frame["script"])
            raise Despawn
        super().apply_frame(frame, variant=variant)

    def frame(self):
        sample = self.trace()
        return list(sample[:7]) + [self.slot(slot) for slot in SLOTS]


class Entrance:
    """Selected entrance, independent of pre-round variant selection and loading input."""

    def __init__(self, oracle, name):
        self.oracle = oracle
        self.name = name
        self.native = oracle.native
        self.native.set_floor(64)
        self.table = oracle.table(name)
        self.table.supported = range(len(self.table.moves))
        self.clips = entries(self.table)
        self.children = {}
        self.native.cpu.mem_map(0x18000000, 0x800000)
        # Keep spawn placement's scratch actor and parent separate from
        # the live objects for the entrance, including chained props.
        self.placement = copy(self.native)
        self.placement.entity = 0x18A00000
        self.native.cpu.mem_map(self.placement.entity, 0x10000)

        roster_anchors.configure(oracle)
        if self.name == "fukua":
            self.native.cpu.mem_map(0x18900000, 0x20000)
            self.native.cpu.mem_map(0x19000000, 0x800000)

    def actor(self, slot, table, side, right):
        native = copy(self.native)
        if slot:
            if slot > 64:
                raise UnsupportedTransition("more than 64 props")
            arena = 0x19000000 if self.name == "fukua" and side else 0x18000000
            native.entity = arena + (slot - 1) * 0x20000
        elif self.name == "fukua" and side:
            native.entity = 0x18900000
        return Actor(native, table, bool(right), 1500 if right else 2250, side)

    def child(self, index):
        if index not in self.children:
            fighter = self.table.fighter["children"][index]
            deck = _Deck(
                self.native,
                fighter["moves"],
                self.table.boxes,
                arena=0x20000000 + 0x1000000 * len(self.children),
            )
            deck.stand, deck.fighter = 0, fighter
            deck.supported = range(len(deck.moves))
            self.children[index] = deck
        return self.children[index]

    def play(self, side, right, variant, limit):
        if self.name == "umbrella":
            # Keep the existing independent canopy, release and one-based
            # prop selector fixture and its explicit 185-tick bound.
            for sample in umbrella_scene(self.oracle, side, right, variant, limit):
                yield {name: fields[:8] for name, fields in sample.items()}
            return
        actor = self.actor(0, self.table, side, right)
        if self.name != "fukua":
            turns = self.turns(actor, side, variant, limit)
            next(turns)
            yield from turns
            return
        # Fukua checks the opposing entity name for Twins and reads
        # the other entrance's live 87 during Run In. Initialize both
        # before the first marker, then scan in player order.
        enemy = self.actor(0, self.table, 1 - side, not right)
        enemy.x, enemy.enemy_x = actor.enemy_x, actor.x
        self.native.put(actor.actor + 0x2D8, "I", enemy.actor)
        self.native.put(enemy.actor + 0x2D8, "I", actor.actor)
        partner = (variant + 1 - 2 * side) % len(self.clips)
        turns = self.turns(actor, side, variant, limit)
        mate = self.turns(enemy, 1 - side, partner, limit)
        next(turns)
        next(mate)
        for _ in range(limit):
            if side:
                next(mate, None)
            sample = next(turns, None)
            if sample is None:
                return
            if not side:
                next(mate, None)
            yield sample

    def attach(self, obj, parent):
        # 004971F0 reads the current record's sprite. A child uses
        # its owner's sprite library, even when attached to a proxy.
        scene = self.oracle.collision
        n = self.native
        record = parent.snapshot()["record"]
        pose = parent.move["frames"][record]["sprites"][1]
        sprite = scene.sprite(self.table, pose) if pose > 1 else 0
        n.put(scene.native_frame(parent) + 4, "I", sprite)
        for point in (parent, obj):
            y = point.y + n.floor
            n.put(point.actor + 0x2F4, "ffii", point.x, y, int(point.x), int(y))
            n.put(point.actor + 0x328, "ff", 0, 0)
        _Throw.call(self, 0x49C4C0, obj.actor)
        _Throw.call(self, 0x49C7B0, obj.actor)
        obj.x, world = struct.unpack("<ff", n.cpu.mem_read(obj.actor + 0x2F4, 8))
        obj.y = world - n.floor

    def turns(self, actor, side, variant, limit, *, outro=False):
        native = self.native
        actor.move = self.clips[variant]
        actor.current = actor.move["index"]
        native.put(actor.actor + 0x2EC, "I", self.table.prepare(actor.current))
        actor.set(0x27, actor.current)
        if not outro:
            actor.set(0x87, 2)
            native.put(actor.actor + 0x2C4, "I", 1 << 20)
        native.put(0xC5EFE4, "I", 0)
        native.put(0xC6DFB4, "I", OriginalCamera.hash("UseAltFramesFrameOverride"))
        objects = []

        def emit(source, request):
            origin = source.x, source.y
            index = request["child"]
            if index >= len(self.table.fighter["children"]):
                raise UnsupportedTransition(f"shared prop {index}")
            obj = self.actor(len(objects) + 1, self.child(index), side, source.right)
            self.placement.cpu.mem_write(self.placement.entity, bytes(0x4800))
            obj.x, obj.y = spawn_at(
                self.placement, source.right, request, *origin, source.slot(0xA4), source.slot(0xA5)
            )
            obj.enemy_x = actor.enemy_x
            obj.support = int(obj.y <= 0)
            native.put(obj.actor + 0x2D4, "I", actor.actor)
            native.put(obj.actor + 0x2E4, "I", source.actor)
            obj.set(0x1B, 0)
            obj.set(0xA0, obj.x)
            obj.set(0xA1, obj.y + native.floor)
            obj.emit = emit
            obj.dispatch(request["script"])
            obj.source = source
            obj.origin = origin
            objects.append((index, obj))

        actor.emit = emit
        yield None
        for _ in range(limit):
            row = {"body": actor.frame()}
            for ord_, (index, obj) in enumerate(objects):
                if obj is None:
                    continue
                mode = obj.slot(0x39)
                if mode == 1:
                    obj.x += obj.source.x - obj.origin[0]
                    obj.y += obj.source.y - obj.origin[1]
                elif mode not in (0, 7, 8):
                    raise UnsupportedTransition(f"prop {index} attachment mode {mode}")
                obj.origin = obj.source.x, obj.source.y
                try:
                    row[f"{index}.{ord_}"] = obj.frame()
                except Despawn:
                    objects[ord_] = (index, None)
                    continue
                mode = obj.slot(0x39)
                if mode in (7, 8):
                    self.attach(obj, actor if mode == 7 else obj.source)
                    row[f"{index}.{ord_}"][4:6] = [obj.x, obj.y]
                elif mode not in (0, 1):
                    raise UnsupportedTransition(f"prop {index} attachment mode {mode}")
            # Child scripts can write the owner's scale on this very tick.
            row["body"][7:] = [actor.slot(slot) for slot in SLOTS]
            yield row
            if not outro and actor.slot(0x87) == 0:
                return


def capture(scene, side, right, variant):
    limit = 185 if scene.name == "umbrella" else 1000
    rows, reason = [], None
    try:
        rows.extend(scene.play(side, right, variant, limit))
    except UnsupportedTransition as exc:
        reason = str(exc)
    except (ValueError, RuntimeError) as exc:
        if not any(
            t in str(exc)
            for t in (
                "Nonterminating marker loop",
                "Unknown command predicate",
                "Unexpected command layout",
                "Command condition too large",
            )
        ):
            raise
        reason = str(exc)
    if not reason and scene.name != "umbrella" and (not rows or rows[-1]["body"][10] != 0):
        reason = f"intro completion not reached in {limit} ticks"
    return dict(rows=rows, reason=reason)
