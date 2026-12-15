"""Bounded paired x86 replays for independently animated striking children."""

import re
import struct

from filia_reference import UnsupportedTransition


SPAWNS = {
    "fukua": {(161, 2), (165, 2), (172, 2), (176, 2), (179, 6),
              (144, 10), (145, 10), (146, 10)},
    "double": {(156, 51), (158, 51), (160, 51)},
    "valentine": {(175, 34), (181, 34), (214, 39), (215, 40)},
    "painwheel": {(182, 26), (183, 27), (184, 28)},
    "squigly": {(285, 66), (180, 51)},
}
CHARACTERS = frozenset(SPAWNS)


def affects(case, frames, reason):
    match = re.fullmatch(r"tick \d+, ([a-z]+) child (\d+) in move (\d+)", reason or "")
    return bool(match and match[1] == case["character"] and
                (int(match[3]), int(match[2])) in SPAWNS.get(match[1], ()))


def _observe(body):
    record, left = struct.unpack("<ii", body.native.cpu.mem_read(body.actor + 0x3a4, 8))
    return dict(child=body.child, move=body.current, record=record, left=left, x=body.x, y=body.y,
                vx=body.slot(0x9e), vy=body.slot(0x9f), stop=body.slot(0x34), pose=body.pose,
                damage=body.hit["damage"] if body.hit else 0, contacts=body.slot(3), resolved=body.connected)


def _attach(scene, owner):
    manager = owner.spawn_objects
    ordinary, resolve, publish = owner.apply_frame, manager.contacts, manager.publish
    allowed = SPAWNS[manager.name]
    routed = False
    previous_mask = 0

    def frame(record, *, variant=False):
        nonlocal routed
        if record["spawns"]:
            remaining = []
            for request in record["spawns"]:
                if (owner.current, request["child"]) not in allowed:
                    remaining.append(request)
                    continue
                if not routed and manager.live:
                    manager.stop("concurrent unrelated child actors")
                routed = True
                actor = manager.spawn(owner, request)
                if actor.native.cpu.mem_read(actor.actor + 0x340, 1)[0]:
                    manager.stop("inherited projectile suppression")
            if len(remaining) != len(record["spawns"]):
                record = dict(record, spawns=remaining)
        return ordinary(record, variant=variant)

    def contacts():
        nonlocal previous_mask
        mask = owner.native.cpu.mem_read(owner.actor + 0x33f, 1)[0]
        before, previous_mask = previous_mask, mask
        if not routed or not manager.live:
            return resolve()
        target = manager.target
        if target.native.cpu.mem_read(target.actor + 0x33f, 1)[0] or mask and mask != before:
            manager.stop("flash onset with a live projectile")
        opposing = getattr(target, "spawn_objects", None)
        if target.hit or target.spike or target.ball or (opposing and opposing.live):
            manager.stop("opposing child or point attack")
        if mask and any(a.hit and a.pose > 1 and not a.paused and not a.connected and a.eligible()
                        for a in manager.live):
            manager.stop("masked projectile attack")
        # 0058DDA1 sorts by the increasing creation IDs. Preserve the
        # manager's order and its first-success limit for each target.
        return resolve()

    def report(row):
        publish(row)
        if routed and scene._spawn_shots is not None:
            scene._spawn_shots(row["tick"], manager.side, [_observe(a) for a in manager.live])

    owner.apply_frame, manager.contacts, manager.publish = frame, contacts, report


def configure(oracle, *, observe=None):
    """Route only the audited origins through the shared x86 actor list."""
    scene = oracle.collision
    if hasattr(scene, "_spawn_shots"):
        if observe is not None:
            scene._spawn_shots = observe
        return
    create = scene.participants
    scene._spawn_shots = observe

    def participants(*args):
        pair = create(*args)
        for owner in pair:
            if owner.tables.arguments[2] in CHARACTERS:
                if not hasattr(owner, "spawn_objects"):
                    raise UnsupportedTransition("install roster_spawn_scene before roster_spawn_shots")
                _attach(scene, owner)
        return pair

    scene.participants = participants
