"""Continue Valentine's Operation after the landing record in longer trials."""

from functools import partial
import struct

from filia_reference import UnsupportedTransition
import roster_operation
from roster_spawn_scene import _read


CHARACTERS = roster_operation.CHARACTERS


def affects(case, frames=None, reason=None):
    return case.get("character") in CHARACTERS and bool(
        reason and reason.endswith("valentine child 53 in move 245"))


def _limit(cpu):
    # 00498E88 issues the initial scan. 00498EAC bounds the number of
    # immediate rescans using the comparison operand from the same image.
    op, count, branch = struct.unpack("<2sIB", cpu.mem_read(0x498EAC, 7))
    if op != b"\x81\xff" or branch != 0x7D:
        raise UnsupportedTransition("unexpected immediate record guard")
    return count + 1


def _records(child, limit):
    for _ in range(limit):
        yield
        if child.dead or not child.slot(0x3A):
            return
    child.manager.stop("cinematic immediate record limit")


def _scan(child, limit):
    # These are single-move nonstriking timelines. The ordinary paired
    # scan stops at 64 records. A child signal can consume the remaining
    # duration of a 300- or 350-tick record on a single scene update.
    n = child.native
    child.set(5, child.support)
    child.threat = False
    if int(child.enemy_x) != int(child.x):
        child.set(0x17, 1 if int(child.enemy_x) > int(child.x) else -1)
    n.put(child.actor + 0x2F4, "ff", child.x, child.y + n.floor)
    n.put(child.actor + 0x328, "ff", *child.pending)
    child.pending = (0, 0)
    child.set(0x14, abs(child.enemy_x - child.x))
    for _ in _records(child, limit):
        child.set(0xA0, child.x)
        child.set(0xA1, child.y + n.floor)
        prior, left = struct.unpack("<ii", n.cpu.mem_read(child.actor + 0x3A4, 8))
        index = child.select()
        if child.current or child.holding:
            child.manager.stop("unexpected cinematic transition")
        child.repeat = prior == index and left > 1
        child.apply_record(index)
        child.set(6, 0)
        child.set(7, 0)
        if child.hit:
            child.manager.stop("unexpected cinematic attack")
    return index


def _install(owner, victim):
    manager, link = owner.spawn_objects, owner.holding
    spawn, ordinary, tick = manager.spawn, owner.apply_frame, link.tick
    limit = _limit(owner.native.cpu)

    def create(carrier, request):
        actor = spawn(carrier, request)
        if actor and actor.child in (53, 54, 55, 56):
            actor.animate = partial(_scan, actor, limit)
        return actor

    def frame(record, *, variant=False):
        if owner.current == 245 and record["spawns"]:
            rest = []
            for request in record["spawns"]:
                if request["child"] == 53:
                    if _read(owner, 0x338) != victim.actor or 53 in manager.created:
                        manager.stop("unexpected Operation cinematic entry")
                    create(owner, request)
                else:
                    rest.append(request)
            record = dict(record, spawns=rest)
        return ordinary(record, variant=variant)

    def after_owner(keys):
        if owner.holding:
            return tick(keys)
        # The stage saved the victim before the old owner advanced.
        # After the unlink, its dispatch selects a new reaction this tick.
        if (owner.current != 247 or _read(owner, 0x338) or _read(victim, 0x334) or
                victim.slot(0x0A) or victim.slot(0x34) or victim.slot(0x3A)):
            manager.stop("unverified Operation cinematic release")
        victim.advance(keys)

    manager.spawn, owner.apply_frame, link.tick = create, frame, after_owner


def configure(oracle):
    roster_operation.configure(oracle)
    scene = oracle.collision
    if getattr(scene, "_operation_cinematic", False):
        return
    capture = scene.capture

    def begin(owner, victim, hits, side):
        recapture = owner.tables.arguments[2] == "valentine" and owner.current == 240
        capture(owner, victim, hits, side)
        if recapture:
            _install(owner, victim)

    scene.capture = begin
    scene._operation_cinematic = True
