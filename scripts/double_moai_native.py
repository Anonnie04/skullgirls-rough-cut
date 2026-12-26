"""Extend only Double's Moai requests through the existing paired child registry.

This module is opt-in. Historical roster comparisons retain their original
cache keys and their stops before a Moai request. No host value enters this
adapter: installed requests, scripts, movement, contacts and destruction run
through the native child machinery already used by the roster fixture.
"""
from functools import partial
import re

from filia_reference import UnsupportedTransition

CHARACTERS = frozenset({"double"})
CHILDREN = frozenset(range(74, 80))


def affects(case, frames=None, reason=None):
    stop = re.fullmatch(r"tick \d+, double child (\d+) in move (\d+)", reason or "")
    return (case.get("character") == "double" and
            (not frames or bool(stop and int(stop[1]) in CHILDREN and 218 <= int(stop[2]) <= 229)))


def _frame(owner, ordinary, record, *, variant=False):
    requests = record["spawns"]
    if 218 <= owner.current <= 229 and any(s["child"] in CHILDREN for s in requests):
        manager = getattr(owner, "spawn_objects", None)
        if manager is None or manager.owner is not owner:
            raise UnsupportedTransition("Moai requires its independently registered owner")
        remaining = []
        for request in requests:
            if request["child"] in CHILDREN:
                manager.spawn(owner, request)
            else:
                remaining.append(request)
        record = dict(record, spawns=remaining)
    return ordinary(record, variant=variant)


def configure(oracle):
    scene = oracle.collision
    create = scene.participants

    def participants(*args):
        pair = create(*args)
        for owner in pair:
            if owner.tables.arguments[2] == "double":
                owner.apply_frame = partial(_frame, owner, owner.apply_frame)
        return pair

    scene.participants = participants


def install():
    import double_moai_native
    import roster_native

    roster_native.install()
    runner = roster_native.runner
    if double_moai_native not in runner.SCENE_FIXES:
        runner.SCENE_FIXES = (*runner.SCENE_FIXES, double_moai_native)
    return runner


if __name__ in ("__main__", "__mp_main__"):
    runner = install()
    if __name__ == "__main__":
        raise SystemExit(runner.main())
