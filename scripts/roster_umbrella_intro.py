"""Check the Umbrella intro body, props, snack, hand and wave spark."""

from copy import copy
import sys

from filia_reference import _Tables, _Trial, _Viewport
from original_camera import OriginalCamera
from original_commands import install_condition
from roster_hunger import compare, run


BODY = ("move", "record", "left", "pose", "x", "y", "right", "scale", "selector", "cursor")
PROP = (*BODY[:8], "opacity", "layer")
NAMES = ("Snack", "WaveHi", "FloatDown")
# The only shared actor slots are in mutually exclusive entrances.
SLOTS = {1: 1, 19: 2, 18: 3, 17: 4, 20: 4, 21: 2, 22: 2, 23: 3}


class Despawn(Exception):
    """The executed FOIT record removed this child."""


class SnackTable(_Tables):
    """The snack and hand follow the spawner's release bit, operand 0xb0."""

    def prepare(self, index):
        if index in self.ready or not index:
            return super().prepare(index)
        transitions = self.moves[index]["transitions"]
        if not transitions:
            return super().prepare(index)
        targets = self.allocate(4 * len(transitions))
        links = self.allocate(4 * len(transitions))
        put = self.native.put
        for i, link in enumerate(transitions):
            condition = link["condition"]
            step, = condition["steps"]
            test, = step["tests"]
            node = self.allocate(1024)
            if test[2] == [0xB0, 0]:
                if condition["reject"] or condition["buffer"] or test[0] not in (18, 21) or not test[1]:
                    raise ValueError("Unexpected snack release predicate")
                # Leave both the spawner lookup and comparison to the
                # native command scan, including each immediate rescan.
                put(node, "HH6I", condition["window"], 0, condition["flags"],
                    node + 32, node + 60, node + 60, 0, 0)
                put(node + 32, "18BHB3xI", *step["directions"], *step["buttons"],
                    step["hold"], step["invert"], node + 256)
                put(node + 256, "9I", *test[2], *test[3], *test[4], 1, 0, test[0])
            else:
                install_condition(self.native.cpu, node, condition, buffered=True)
            put(links + 4 * i, "I", node)
            put(targets + 4 * i, "I", self.definitions[link["target"]])
        put(self.definitions[index] + 2, "H2I", len(transitions), targets, links)
        self.ready.add(index)
        return self.definitions[index]


class Clip(_Trial):
    def __init__(self, native, table, right, x, side):
        super().__init__(native, table, table.fighter, right, x, 780)
        self.requests = []
        self.set(0x19, side + 1)
        self.pose = 1
        self.layer = self.fighter["draw_layer"]

    def apply_frame(self, frame, *, variant=False):
        if frame["destroy"]:
            raise Despawn
        self.requests.extend(frame["spawns"])
        if "draw_layer" in frame:
            self.layer = frame["draw_layer"]
        if not variant and frame["sprites"][1] == 1:
            self.pose = 1
        super().apply_frame(dict(frame, spawns=[]), variant=variant)

    def trace(self, *, body=False):
        from unicorn.x86_const import UC_X86_REG_ESI
        self.advance(0)
        # The original checks the current move's category before using the
        # one-based frame override. Reading the parent's idle clock alone
        # misses the handoff from the walking proxy to the closed umbrella.
        self.native.cpu.reg_write(UC_X86_REG_ESI, self.actor)
        self.scan(0x49BC25, 0x49BC5C)
        row = self.snapshot()
        record = row["record"]
        pose = self.move["frames"][record]["sprites"][1] or self.pose
        return [self.current, record, row["ticks_left"], pose, self.x, self.y, int(self.right), self.slot(0xA4),
                *([self.slot(0x63), self.slot(0x8B)] if body else [self.slot(0xA6), self.layer])]


def scene(oracle, side, right, variant, count):
    table = oracle.table("umbrella")
    native = oracle.native
    native.set_floor(64)
    table.supported = range(len(table.moves))
    body = Clip(native, table, right, 1500 if right else 2250, side)
    body.current = (604, 606, 608)[variant]
    body.move = table.moves[body.current]
    native.put(body.actor + 0x2EC, "I", table.prepare(body.current))
    body.set(0x27, body.current)
    body.set(0x87, 2)
    body.set(0x68, 3)
    native.put(body.actor + 0x2C4, "I", (1 << 10) | (1 << 20))
    native.put(0xC5EFE4, "I", 0)
    native.put(0xC6DFB4, "I", OriginalCamera.hash("UseAltFramesFrameOverride"))
    initial, = (s for f in table.moves[20]["frames"] for v in f["variants"]
                for s in v["spawns"] if s["child"] == 1)
    body.requests.append(initial)
    children = {}
    definitions = getattr(oracle, "props", {})
    oracle.props = definitions

    def spawn(carrier, request):
        i = request["child"]
        if i not in SLOTS:
            return
        if SLOTS[i] in map(SLOTS.get, children) or request["x"] or request["y"]:
            raise ValueError("Unexpected Umbrella prop spawn")
        actor = copy(native)
        actor.entity += SLOTS[i] * 0x20000
        if i not in definitions:
            fighter = table.fighter["children"][i]
            child_table = SnackTable if i in (18, 19) else _Tables
            deck = definitions[i] = child_table(native, fighter["moves"], table.boxes,
                                                arena=0x5000000 + 0x1000000 * len(definitions))
            deck.stand = 0
            deck.supported = range(len(deck.moves))
            deck.fighter = fighter
        child = children[i] = Clip(actor, definitions[i], right, carrier.x, side)
        actor.put(child.actor + 0x2D4, "I", body.actor)
        actor.put(child.actor + 0x2E4, "I", carrier.actor)
        if i == 21:
            view = _Viewport(body)
            for j, address in enumerate(view.bodies):
                view.actor(address, j, body.x if j == 0 else body.enemy_x, 0,
                           right if j == 0 else not right, table.fighter["camera_bounds"])
            child.set(0x11, view.update(True)[6] + native.floor)
        child.enemy_x = body.enemy_x
        child.dispatch(request["script"])

    for _ in range(count):
        row = {"body": body.trace(body=True)}
        for request in body.requests:
            spawn(body, request)
        body.requests.clear()
        old_tags = None
        try:
            for i in SLOTS:
                if i not in children:
                    continue
                child = children[i]
                if i == 23 and 22 in children:
                    # 0x39=1 follows the walking spawner at zero offset.
                    if child.slot(0x39) != 1:
                        raise ValueError("Unexpected canopy attachment mode")
                    child.x = children[22].x
                try:
                    row[str(i)] = child.trace()
                except Despawn:
                    del children[i]
                    if i == 22:
                        # Make the removed spawner's categories unavailable
                        # for the canopy's own native destruction predicate.
                        tags = child.tables.definitions[0] + 0x20
                        old_tags = bytes(native.cpu.mem_read(tags, 12))
                        native.put(tags, "3I", 0, 0, 0)
                    continue
                for request in child.requests:
                    spawn(child, request)
                child.requests.clear()
        finally:
            if old_tags is not None:
                native.cpu.mem_write(tags, old_tags)
        yield row


def trials():
    for variant, label in enumerate(NAMES):
        for side in (0, 1):
            for right in (0, 1):
                yield f"{label}.p{side+1}.{'r' if right else 'l'}", side, right, variant, 0, 185


def generate(oracle, rows):
    return {name: list(scene(oracle, side, right, variant, count))
            for name, side, right, variant, _, count in rows}


def check(item, expected, host):
    name, _, _, variant, _, _ = item
    if expected[0]["body"][0] != (604, 606, 608)[variant]:
        raise ValueError(f"Unreached entry in {name}")
    if variant == 0 and len({row["1"][3] for row in expected if row["1"][0] == 2}) != 6:
        raise ValueError(f"Missing idle prop animation in {name}")
    if variant == 0 and not (any({"17", "18", "19"} <= row.keys() for row in expected)
                             and any(row.get("18", [None])[0] == 2 for row in expected)
                             and not {"17", "18", "19"}.intersection(expected[-1])):
        raise ValueError(f"Missing original Snack handoff or cleanup in {name}")
    if variant == 1 and not ("23" in expected[0] and "23" not in expected[-1]
                             and "20" in expected[-1]
                             and any(row["1"][0] == 12 for row in expected)):
        raise ValueError(f"Missing canopy handoff in {name}")
    if variant == 2 and not (expected[0]["21"][5] > 0 and expected[-1]["21"][5] == 0):
        raise ValueError(f"Missing original landing in {name}")
    first = None
    ticks = 0
    for tick, (sample, values) in enumerate(zip(expected, host, strict=True)):
        if len(values) < 10 or (len(values) - 10) % 15:
            raise ValueError(f"Invalid prop trace at {name} tick {tick}")
        active = {"body": values[:10]}
        for j in range(10, len(values), 15):
            index = str(int(values[j]))
            if index in active:
                raise ValueError(f"Duplicate prop at {name} tick {tick}")
            active[index] = values[j+1:j+15]
        diff = {}
        for index in ("body", *map(str, SLOTS)):
            if index not in sample or index not in active:
                if (index in sample) != (index in active):
                    diff[index] = [index in sample, index in active]
                continue
            ticks += int(index != "body")
            for key, e, a in zip(BODY if index == "body" else PROP, sample[index], active[index][:10], strict=True):
                if not compare.filia.equal(e, a):
                    diff[f"{index}.{key}"] = [e, a]
        if "22" in active and "23" in active:
            walk, canopy = active["22"], active["23"]
            if walk[12] != canopy[13] or not 0 <= canopy[10] < walk[10]:
                diff["canopy_link_or_order"] = [walk[10:], canopy[10:]]
        if diff and first is None:
            first = dict(tick=tick, differences=diff)
    return dict(first=first, child_ticks=ticks)


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:], __doc__, __file__, "--prop-trace", list(trials()), generate, check))
