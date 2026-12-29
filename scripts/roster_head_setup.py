"""Restore the persistent head for Fortune's Head Bowl and Headsplosion trials."""

import struct

from filia_reference import UnsupportedTransition


CHARACTERS = frozenset({"msfortune"})
_FAMILIES = frozenset((*range(157, 167), *range(209, 214)))


def affects(case, frames=None, reason=None):
    """Every neutral Fortune scene begins after the original CreateHead."""
    # The destination may be a headless Rekka rather than Head Bowl itself.
    # Selecting initialization by the requested final move omitted its live
    # owner relationship even when the legal input prefix detached the head.
    return case.get("character") in CHARACTERS


def _setup(manager):
    from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_ESI

    owner = manager.owner
    setup = owner.fighter["moves"][20]
    if setup["name"] != "CreateHead" or setup["successor"] != owner.tables.stand:
        raise UnsupportedTransition("unexpected persistent head initializer")
    frame, = setup["frames"]
    variant, = frame["variants"]
    spawn, = variant["spawns"]
    if spawn["child"] or manager.created or owner.matches(variant["condition"], buffered=True):
        raise UnsupportedTransition("unexpected head setup latch")
    head = manager.spawn(owner, spawn)
    # 0049A320 applied the installed spawn origin. Rebind the spawner,
    # point owner and opponent via 0049A412 once the paired links exist.
    cpu = owner.native.cpu
    cpu.reg_write(UC_X86_REG_EDI, owner.actor)
    cpu.reg_write(UC_X86_REG_ESI, head.actor)
    owner.native.run(0x49A412, 0x49A430)
    parent, target = struct.unpack("<II", cpu.mem_read(head.actor + 0x2D4, 8))
    carrier, = struct.unpack("<I", cpu.mem_read(head.actor + 0x2E4, 4))
    if (parent, target, carrier) != (owner.actor, manager.target.actor, owner.actor):
        raise UnsupportedTransition("inconsistent original head links")
    if head.slot(0x39) != 1 or head.slot(0x3A) or head.history != owner.history:
        raise UnsupportedTransition("unexpected initial head clock")

    # Headsplosion_End can emit an active explosion once the persistent
    # actor signals the point. Keep the native contact and child checks.
    ordinary = owner.apply_frame

    def emit(record, *, variant=False):
        if owner.current == 213 and record["spawns"]:
            rest = []
            for request in record["spawns"]:
                if request["child"] == 43:
                    manager.spawn(owner, request)
                else:
                    rest.append(request)
            record = dict(record, spawns=rest)
        return ordinary(record, variant=variant)

    owner.apply_frame = emit


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_head_setup", False):
        return
    create, run = scene.participants, oracle.run_case
    selected = False

    def participants(*args):
        pair = create(*args)
        if not selected:
            return pair
        point = pair[0]
        first = point.begin

        def setup():
            # Both point pointers and team slots are now live. This
            # occurs before the first point samples an input.
            point.begin = first
            for fighter in pair:
                if fighter.tables.arguments[2] in CHARACTERS:
                    _setup(fighter.spawn_objects)
            return first()

        point.begin = setup
        return pair

    def run_case(case):
        nonlocal selected
        selected = affects(case)
        try:
            yield from run(case)
        finally:
            selected = False

    scene.participants = participants
    oracle.run_case = run_case
    scene._head_setup = True
