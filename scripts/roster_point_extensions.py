"""Add the two c.MP follow-up children to Eliza's native actor scan.

As an entry point, enable this extension and roster_point_projectile
on top of roster_native. Importing either module has no side effects.
"""

from filia_reference import UnsupportedTransition

CHARACTERS = frozenset({"eliza"})


def affects(case, frames=None, reason=None):
    return (case.get("character") in CHARACTERS and
            (not frames or "eliza child 20 in move 139" in (reason or "")))


def _attach(owner):
    ordinary = owner.apply_frame

    def frame(record, *, variant=False):
        requests = record["spawns"]
        if owner.current == 139 and any(s["child"] in (20, 21) for s in requests):
            if ([s["child"] for s in requests] != [20, 21] or
                    [s["x"] for s in requests] != [-120, 0] or
                    any(s["y"] or s["flags"] != 2 or s["script"] !=
                        [[1, False, [0, 0], [0, 0], [1, 57]]] for s in requests)):
                raise UnsupportedTransition("unexpected c.MP_2nd helper requests")
            # Use the paired actor registry. It dispatches the original
            # child records, hit descriptors and terminal destroy flags.
            for s in requests:
                owner.spawn_objects.spawn(owner, s)
            record = dict(record, spawns=[])
        return ordinary(record, variant=variant)

    owner.apply_frame = frame


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_nose_pair", False):
        return
    create = scene.participants

    def participants(*args):
        pair = create(*args)
        for point in pair:
            if point.tables.arguments[2] == "eliza":
                _attach(point)
        return pair

    scene.participants = participants
    scene._nose_pair = True


if __name__ in ("__main__", "__mp_main__"):
    import roster_native
    import roster_point_extensions
    import roster_point_projectile

    roster_native.install()
    runner = roster_native.runner
    for adapter in (roster_point_projectile, roster_point_extensions):
        if adapter not in runner.SCENE_FIXES:
            runner.SCENE_FIXES = (adapter, *runner.SCENE_FIXES)
    if __name__ == "__main__":
        raise SystemExit(runner.main())
