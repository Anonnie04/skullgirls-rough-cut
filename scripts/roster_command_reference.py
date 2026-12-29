"""Execute the six direct-input supplements with the native turn counter.

Standalone entry point built on roster_native. No historical cache key or
scene changes when imported without this entry point.
"""

from copy import copy
from functools import partial

from filia_reference import UnsupportedTransition, _Throw
from roster_special_capture import _pointer

CHARACTERS = frozenset({"cerebella", "fukua", "umbrella", "beowulf"})
_HANDOFFS = {
    ("cerebella", 166): ("s.GorillaThrow", 167, "Gorilla_Pull"),
    ("cerebella", 218): ("s.SuperThrow", 219, "SuperThrow_Throw1"),
    ("fukua", 152): ("s.CmdThrow", 156, "CmdThrowSuccess"),
    ("fukua", 155): ("s.ArmoredCmdThrow_ForReal", 156, "CmdThrowSuccess"),
    ("fukua", 168): ("s.SuperThrow", 170, "SuperThrowSuccess"),
}
_HELPERS = {
    ("cerebella", 223): (7, -385, 1625),
    ("fukua", 170): (0, 0, 0),
}


def affects(case, frames=None, reason=None):
    # 004A3810 reads the whole sampled history. Do not infer whether it
    # could have selected another move from a previous visible sequence.
    return case["character"] in CHARACTERS


def _sample(point, sample, keys):
    from unicorn.x86_const import UC_X86_REG_ECX, UC_X86_REG_ESP
    sample(keys)
    # Same order as OriginalRotation.step and the reserve sequel probe.
    # The original publishes slot 23 and handles both directions itself.
    n = point.native
    n.put(n.stack, "II", n.stop, 1)
    n.cpu.reg_write(UC_X86_REG_ECX, point.actor)
    n.cpu.reg_write(UC_X86_REG_ESP, n.stack)
    n.run(0x4A3810, n.stop)


def _frame(owner, target, ordinary, record, *, variant=False):
    request = _HELPERS.get((owner.tables.arguments[2], owner.current))
    if request and record["spawns"]:
        spawns = record["spawns"]
        if (len(spawns) != 1 or spawns[0]["flags"] != 2 or
                (spawns[0]["child"], spawns[0]["x"], spawns[0]["y"]) != request):
            raise UnsupportedTransition("unexpected command throw child")
        manager = getattr(owner, "spawn_objects", None)
        # Cerebella's object is born while linked. Fukua has released
        # already and the child instead inherits her last contact.
        linked = request[0] == 7
        if (manager is None or manager.owner is not owner or manager.target is not target or
                bool(owner.holding) != linked or _pointer(owner, 0x338) != (target.actor if linked else 0)):
            raise UnsupportedTransition("unexpected command throw helper ownership")
        child = manager.spawn(owner, spawns[0])
        if child is None or _pointer(child, 0x2e0) != target.actor:
            raise UnsupportedTransition("missing command throw child target")
        record = dict(record, spawns=[])
    return ordinary(record, variant=variant)


def _floor(owner):
    # Fukua's success records clear A2 while the thrower descends
    # below the stage. After the unlink the ordinary point step defaults
    # to collision enabled. Preserve the actual +288 read by 0049C98D
    # until the authored recovery sets it again. Children already pass
    # their own collision mode on every call.
    owner.native = native = copy(owner.native)
    ordinary = native.step

    def step(*args, **kwargs):
        if owner.current in (156, 170) and "collide" not in kwargs:
            kwargs["collide"] = bool(int(owner.slot(0xa2)))
        return ordinary(*args, **kwargs)

    native.step = step


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_turn_commands", False):
        return
    create, previous = scene.participants, scene.capture

    def participants(*args):
        pair = create(*args)
        for side, point in enumerate(pair):
            if point.tables.arguments[2] in CHARACTERS:
                point.native.put(point.actor + 0x343, "b", -1)
                point.sample = partial(_sample, point, point.sample)
                point.apply_frame = partial(_frame, point, pair[1-side], point.apply_frame)
                if point.tables.arguments[2] == "fukua":
                    _floor(point)
        return pair

    def capture(owner, target, hits, side):
        link = _HANDOFFS.get((owner.tables.arguments[2], owner.current))
        if not link:
            return previous(owner, target, hits, side)
        if (owner.move["name"] != link[0] or owner.holding or target.holding or
                _pointer(owner, 0x338) != target.actor or _pointer(target, 0x334) != owner.actor):
            raise UnsupportedTransition("unconfirmed command throw handoff")
        # Only 004A0F82 can enter this path. _Throw checks the victim
        # definition and runs the attacker's immediate authored selection.
        _Throw(scene, owner, target, hits, side)
        if (owner.current, owner.move["name"]) != link[1:]:
            raise UnsupportedTransition("unexpected command throw successor")

    scene.participants = participants
    scene.capture = capture
    scene._turn_commands = True


if __name__ in ("__main__", "__mp_main__"):
    import roster_command_reference
    import roster_native
    import roster_point_extensions
    import roster_point_projectile

    roster_native.install()
    runner = roster_native.runner
    for adapter in (roster_point_projectile, roster_point_extensions, roster_command_reference):
        if adapter not in runner.SCENE_FIXES:
            runner.SCENE_FIXES = (adapter, *runner.SCENE_FIXES)
    if __name__ == "__main__":
        raise SystemExit(runner.main())
