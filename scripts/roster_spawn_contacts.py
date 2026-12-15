"""Measure the flame controllers emitted by native point and projectile hits."""

import re
import struct
from functools import partial

from filia_reference import UnsupportedTransition, _Projectile
from roster_animation_flags import _expressions, _parts
from roster_entities import ACTORS, LIMIT, STRIDE, _Child, _Despawn, _Manager


# Data indices belong to each fighter's root table, including child hits.
FLAMES = {"annie": (35, 2932681131), "squigly": (89, 1412839914), "parasoul": (66, 442949281)}
POINTS = {"annie": (207,), "squigly": (125, 132)}
PROJECTILES = {"parasoul": (32, 34, 49, 50), "annie": (15, 22), "squigly": (76,)}
CHARACTERS = frozenset(FLAMES) | {"peacock"}


def affects(case, frames, reason):
    name = case["character"]
    if not reason or name not in CHARACTERS:
        return False
    if name == "parasoul":
        return bool(re.fullmatch(r"tick \d+, live tear contact requires child 66", reason))
    if name == "peacock":
        return bool(re.fullmatch(r"tick \d+, nested item child 39", reason))
    return any(reason.endswith(f"{name} post-contact child {FLAMES[name][0]} in move {move}")
               for move in POINTS[name])


def _audit(table, index):
    """Restrict this observer to manager and burst with no gameplay writes."""
    children = table.fighter["children"]
    if not 0 <= index < len(children) - 1:
        return False
    for offset in (0, 1):
        child = children[index + offset]
        moves = child["moves"]
        if not moves or any(child["entity_scripts"]):
            return False
        if moves[0]["name"] != ("Flame_Burst" if offset else "Flame_Manager"):
            return False
        for frame in _parts(moves):
            pose = frame.get("sprites", [0, 0])[1]
            if frame["flags"] or frame["hit"] or (pose > 1 and any(table.boxes[pose-1])):
                return False
            if any(offset or spawn["child"] != index + 1 for spawn in frame["spawns"]):
                return False
        for op, test, a, b, dest in _expressions(child):
            if op not in (1, 2, 3, 4, 5, 14, 15, 17, 18, 20, 21, 23, 27, 35, 50):
                return False
            if not test and dest[0] not in (1, 32):
                return False
            if op == 27 and (offset or dest[0] != 1 or dest[1] not in (99, 100, 101)):
                return False
            for flags, value in ((a, b, dest) if test else (a, b)):
                if flags == 129 and value in (56, 77, 160, 161, 164, 165, 166):
                    continue
                if flags == 9 and value == 39 and op == 50:
                    continue
                if flags not in (0, 1, 4, 32, 36):
                    return False
                if not offset and flags == 1 and value in (99, 100, 101):
                    return False
    return True


def _bind(body, target):
    body._flame_target = target
    body.native.put(body.actor + 0x2e0, "I", target)
    # Only the three manager color channels are omitted. The audit
    # rejects any read of these slots. Every random draw stays live.
    dispatch = body.dispatch

    def apply(script):
        dispatch([e for e in script if e[0] != 27])

    body.dispatch = apply


class _Flames(_Manager):
    """Keep post-contact burst slots separate from the attacker's ordinary emitters."""

    def spawn(self, carrier, record):
        if len(self.created) < LIMIT:
            super().spawn(carrier, record)
        else:
            # A long Sagan Beam can emit more than 48 bursts. The audit
            # proves a burst cannot have descendants. Reuse only a retired
            # slot of that same leaf type, never its manager or a live slot.
            index = record["child"]
            name = self.owner.tables.arguments[2]
            busy = {body.native.entity for body in self.children}
            slot = next((self.side*LIMIT + i for i, old in enumerate(self.created[:LIMIT])
                         if old == index and ACTORS + (self.side*LIMIT + i)*STRIDE not in busy), None)
            if slot is None or index != FLAMES[name][0] + 1 or not self.stream:
                raise UnsupportedTransition("flame allocation bound")
            self.children.append(_Child(self, carrier, record, slot, self.decks[name, index]))
            self.created.append(index)
        if hasattr(carrier, "_flame_target"):
            _bind(self.children[-1], carrier._flame_target)


class _Emission:
    def __init__(self, manager, source, target, index):
        self.manager, self.source, self.target = manager, source, target
        self.index = index

    def capture(self, raw, position):
        # This callback executes inside the native strike. Never nest
        # another Unicorn invocation. Preserve the state at 004A1211,
        # before the ordinary pair runs the victim's reaction markers.
        return position, bytes(raw.mem_read(self.target.actor, 0x400))

    def enter(self, emission):
        from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_ESI

        position, snapshot = emission
        manager = self.manager
        first = len(manager.children)
        manager.spawn(self.source, dict(child=self.index, flags=2, x=0, y=0, script=[]))
        body = manager.children[first]
        n = body.native
        # The absolute spawn branch precedes the first call to the record
        # loop in FUN_0049a260. Supply the two integer world coordinates.
        n.put(n.entity + 0x2fc, "ii", 0, 0)
        n.put(n.stack + 0x10, "ii", *position)
        n.cpu.reg_write(UC_X86_REG_ESI, n.entity)
        n.cpu.reg_write(UC_X86_REG_EBP, n.stack)
        n.run(0x49a3d4, 0x49a406)
        x, y = n.get(0x328, "ff")
        body.x, body.y, body.support = x, y - n.floor, int(y <= n.floor)
        saved = n.entity + 0x6000
        n.cpu.mem_write(saved, snapshot)
        _bind(body, saved)
        cursor = first
        while cursor < len(manager.children):
            current = manager.children[cursor]
            current.enemy_x = manager.owner.enemy_x
            try:
                current.animate()
            except _Despawn:
                manager.children.pop(cursor)
            else:
                cursor += 1
        for current in manager.children[first:]:
            current._flame_target = self.target.actor
            n.put(current.actor + 0x2e0, "I", self.target.actor)


class _Spawns:
    def __init__(self):
        self.checked = set()
        self.allocated = False

    def weight(self, source, frame):
        # FUN_0049a7f0 calls the spawn iterator at 0049adba before the
        # script at 0049ae9a flips the sign and adds seven delay ticks.
        if (source.child != 33 or source.move["name"] != "LeiLeiWeight_Land" or
                frame["ticks"] != 8 or frame["variants"] or len(frame["spawns"]) != 1 or
                frame["spawns"][0]["child"] != 39 or not source.batch.seeded):
            raise UnsupportedTransition("unrecognized weight emitter")
        source.batch.spawn(source.parent.side, frame["spawns"][0], source)

    def supports(self, source, hit):
        if hit["child_on_hit"] < 0:
            return False
        projectile = isinstance(source, _Projectile)
        owner = source.parent if projectile else source
        if not hasattr(owner, "tables"):
            return False
        name = owner.tables.arguments[2]
        if name not in FLAMES or hit["child_on_hit"] != FLAMES[name][0]:
            return False
        if projectile:
            return source.child in PROJECTILES.get(name, ())
        return source.current in POINTS.get(name, ())

    def prepare(self, source, target, hit):
        if not self.supports(source, hit):
            return None
        owner = source.parent if isinstance(source, _Projectile) else source
        table = owner.tables
        name = table.arguments[2]
        index, tag = FLAMES[name]
        guard = [[21, True, [1, 27], [0, 0], [1, 26]],
                 [18, True, [1, 144], [0, 0], [0, 0]],
                 [23, True, [1, 77], [0, 0], [36, tag]]]
        # Egret bullets additionally test the recipient before the hit.
        # Preserve that first list for 0049ee78 as well as the flame guard.
        tests, on_hit = hit["scripts"][2:4]
        allowed = ([],)
        if name == "parasoul" and source.child == 49:
            allowed = tuple([[23, True, [1, 175], [0, 0], [36, token]]]
                            for token in (3613622873, 3613649073))
        elif name == "parasoul" and source.child == 50:
            allowed = ([[33, True, [1, 39], [0, 0], [36, 2557222561]]],)
        if (hit["child_on_hit"] != index or hit["hit_flags"] != (31 if tests else 27)
                or tests not in allowed or on_hit != guard):
            raise UnsupportedTransition(f"unexpected {name} flame descriptor")
        manager = getattr(owner, "paired_children", None)
        if manager is None or manager.owner.actor != owner.actor:
            raise UnsupportedTransition(f"unbound {name} flame owner")
        if table not in self.checked:
            if not _audit(table, index):
                raise UnsupportedTransition(f"unverified {name} flame controller")
            self.checked.add(table)
        point = manager.owner
        if not hasattr(point, "flames"):
            # Two additional bounded pools above the entity manager, below
            # the other paired projectiles. Preserve the scene RNG and decks.
            if not self.allocated:
                point.native.cpu.mem_map(ACTORS + 2*LIMIT*STRIDE, 2*LIMIT*STRIDE)
                self.allocated = True
            point.flames = _Flames(point, manager.side + 2, manager.decks, manager.stream)
            point.tick_children = partial(point.flames.tick, point.tick_children)
        return _Emission(point.flames, source, target, index)


def configure(oracle):
    scene = oracle.collision
    if not hasattr(scene, "_spawn_contacts"):
        scene._spawn_contacts = _Spawns()
