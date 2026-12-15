"""Paired, offline original-game replay using the installed fighter tables.

The caller supplies absolute P1/P2 input masks and the starting positions.
The only executable run outside the emulator is the static FOIT exporter.
"""

from copy import copy
import json
import subprocess

from filia_reference import (FiliaReference, UnsupportedTransition, _Collision,
                             _Tables, _Throw, _Trial)
from original_floor import bits


def _visual_children(fighter):
    """Conservative closure of children with only local animation effects.

    Do not discard an emitter merely because it has no hit of its own.
    Its descendants or writes into other actors may control gameplay.
    """
    # In these two pinned tables flame and impact effects clear the
    # parent's flag 18. No solo root move reads it (the only Parasoul
    # read is Intro_Soldiers, outside this post-intro fixture).
    animation_flag = fighter["entity_name"] in ("Parasoul", "Peacock")

    def local(script):
        return all(dest[0] in (1, 32) or (animation_flag and dest == [40, bits(18)])
                   for _, _, _, _, dest in script)

    def dependencies(child):
        if not all(map(local, child["entity_scripts"])):
            return None
        emitted = set()
        for move in child["moves"]:
            if not local(move["script"]):
                return None
            frames = list(move["frames"])
            if move["tick"]:
                frames.append(move["tick"]["frame"])
            for frame in frames:
                for part in [frame, *frame["variants"]]:
                    if part["hit"] or not local(part["script"]):
                        return None
                    for spawn in part["spawns"]:
                        if not local(spawn["script"]):
                            return None
                        emitted.add(spawn["child"])
        return emitted

    graph = {i: dependencies(c) for i, c in enumerate(fighter["children"])}
    # The root deck uses 0xffff for shared effects, e.g. crouch dust.
    visual = {0xffff}
    while True:
        new = {i for i, children in graph.items() if children is not None and children <= visual}
        if new <= visual:
            return visual
        visual.update(new)


class _RosterTables(_Tables):
    def __init__(self, native, fighter, boxes, arena, arguments):
        self.fighter = fighter
        self.arguments = arguments
        self.points, self.sprites = None, {}
        moves = fighter["moves"]
        ids = {m["name"]: m["index"] for m in moves}
        self.stand = ids["Stand"]
        self.throw_stun = ids["Throw_Stun"]
        self.supported = range(ids["TagOut1_ForReal"])
        self.visual = _visual_children(fighter)
        super().__init__(native, moves, boxes, arena=arena)

    def prepare(self, index):
        try:
            return super().prepare(index)
        except ValueError as err:
            # These are explicit representational limits of the x86
            # condition packer, not a reason to omit a transition.
            if str(err) not in ("Unknown command predicate", "Unexpected command layout",
                                "Command condition too large"):
                raise
            raise UnsupportedTransition(f"{self.arguments[2]} move {index}: {err}") from err


class _RosterPoint(_Trial):
    def __init__(self, native, table, right, x, gap, meter):
        super().__init__(native, table, table.fighter, right, x, gap, paired=True)
        self.pose = next(f["sprites"][1] for f in self.move["frames"] if f["sprites"][1] > 1)
        self.set(0x42, meter)
        if table.stand == 21:
            # Start after CreatePersistentObjects (CreateHead for Fortune),
            # the same post-setup condition as original_fenrir.Recovery.
            # Read the native setup latch from the installed definition.
            setup = table.moves[20]
            if setup["name"] not in ("CreatePersistentObjects", "CreateHead"):
                raise UnsupportedTransition(f"unknown pre-Stand entry {setup['name']}")
            latch, = (op for frame in setup["frames"] for part in [frame, *frame["variants"]]
                      for op in part["script"] if op[4] == [32, bits(10)])
            self.dispatch([latch])
        if table.arguments[2] == "umbrella":
            # Start at the normal, post-setup hunger tier, as in
            # original_floor.compare_jumps. This is not a manager replay.
            if not 223 <= self.slot(0x6A) < 777 or self.slot(0x64) != 0:
                raise UnsupportedTransition("unexpected initial hunger state")
            self.set(0x68, 3)

    def dispatch(self, script):
        # These opcodes call back into the scene's character-specific
        # registry. Do not call an uninitialized function pointer.
        if any(e[0] >= 0x76 for e in script):
            raise UnsupportedTransition(f"character callback in {self.move['name']}")
        super().dispatch(script)

    def apply_frame(self, frame, *, variant=False):
        if self.tables.arguments[2] != "filia" and frame["spawns"]:
            for spawn in frame["spawns"]:
                child = spawn["child"]
                if child not in self.tables.visual or any(e[4][0] not in (1, 32) for e in spawn["script"]):
                    raise UnsupportedTransition(
                        f"{self.tables.arguments[2]} child {child} in move {self.current}")
            frame = dict(frame, spawns=[])
        super().apply_frame(frame, variant=variant)


class _RosterCollision(_Collision):
    second_player_flash = True

    def participants(self, reference, right, x, gap):
        p1, p2 = self.sides
        other = copy(self.native)
        other.entity += 0x40000
        first = _RosterPoint(self.native, p1, right, x, gap, self.meter[0])
        second = _RosterPoint(other, p2, not right, first.enemy_x, gap, self.meter[1])
        return first, second

    def geometry(self, point):
        tables = point.tables if hasattr(point, "tables") else point.parent.tables
        if not 1 <= point.pose <= len(tables.boxes):
            raise UnsupportedTransition(f"no geometry for {tables.arguments[2]} pose {point.pose}")
        return tables.boxes[point.pose - 1]

    def sprite(self, tables, pose):
        # Native sprite pointers must be keyed by character as well as pose.
        self.boxes = tables.boxes
        self.points_args = [*tables.arguments, "--points"]
        self.points, self.sprites = tables.points, tables.sprites
        pointer = super().sprite(tables, pose)
        tables.points = self.points
        return pointer

    def contact_supported(self, attacker):
        # The common descriptor checks in native_contact still reject
        # conditional expressions and unmodeled spawn-on-hit callbacks.
        return attacker.current in attacker.tables.supported

    def capture(self, source, target, hits, side):
        if not source.move["name"].startswith(("s.Throw", "s.KaraThrow", "j.Throw", "j.KaraThrow")):
            raise UnsupportedTransition(f"capture in {source.move['name']}")
        _Throw(self, source, target, hits, side)

    def extra_fields(self, first, second):
        row = second.snapshot()
        return dict(holding=int(bool(first.holding)), p2_holding=int(bool(second.holding)),
                    **{"p2_" + k: row[k] for k in ("move", "record", "ticks_left", "active", "damage", "eligible")})


class RosterReference(FiliaReference):
    """Use a single pinned image per worker and prepare tables on demand."""

    def __init__(self, exe, dump, data, module_dir=None):
        super().__init__(exe, dump, data, module_dir=module_dir)
        self.dump, self.data = dump, data
        self.collision = _RosterCollision(self)
        self.roster = {}

    def table(self, name):
        if name not in self.roster:
            args = [self.dump, self.data, name]
            if name == "filia":
                fighter, boxes = self.fighter, self.tables.boxes
            else:
                fighter = json.loads(subprocess.check_output(args, timeout=120))
                boxes = json.loads(subprocess.check_output([*args, "--boxes"], timeout=120))
            arena = 0x3100000 + 0x1000000 * len(self.roster)
            self.roster[name] = _RosterTables(self.native, fighter, boxes, arena, args)
        return self.roster[name]

    def run_case(self, case):
        if case.get("requires") or "recovery_source" in case:
            raise UnsupportedTransition("scenario requires a separate setup")
        character, opponent = case["character"], case["opponent"]
        if opponent not in (character, "filia"):
            raise UnsupportedTransition(f"deferred opponent {opponent}")
        if case["player"] not in (1, 2):
            raise ValueError("Expected an absolute player assignment")
        names = (character, opponent) if case["player"] == 1 else (opponent, character)
        self.collision.sides = tuple(self.table(n) for n in names)
        self.collision.meter = case.get("meter", (500, 500))
        self.native.put(0xC5EFE4, "I", 0)
        p1, p2 = zip(*case["frames"], strict=True)
        yield from self.run(p1, p2_inputs=p2, right=case["facing_right"], gap=case["gap"], x=case.get("x"))
