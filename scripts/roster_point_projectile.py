"""Submit separated Peacock point/George collisions in native scan order.

At 0058DDA7 the original orders actors by creation ID. 0058E260 visits
ordinary attacks in that order. Only a contact reserves the recipient
(0058E36A). Keep the prior refusal for a point overlap or
a contact that the ordinary paired replay does not actually attempt.
"""
from functools import partial

from filia_reference import UnsupportedTransition
from roster_projectiles import _Batch, Shot
from roster_visuals import _disjoint

CHARACTERS = frozenset({"peacock"})


def affects(case, frames=None, reason=None):
    # The extension can run only where _Batch.contacts previously refused a
    # live actor. A completed original replay cannot have taken this path.
    return (case.get("character") in CHARACTERS
            and (not frames or "concurrent point and projectile attack" in (reason or "")))


def _schedule(batch, ordinary, waiting):
    side = batch.owner
    if side is None:
        return ordinary()
    point, target = batch.pair[side], batch.pair[1 - side]
    ready = [c for c in batch.objects if c.alive and c.hit and not c.connected]
    if (not ready or point.tables.arguments[2] != "peacock" or not point.hit
            or point.stamp == batch.consumed[side] or point.holding or target.holding
            or not batch.advanced or target.ball or target.spike or target.hit
            or point.current not in (122, 124, 126) or point.hit["height"] & 4
            or any(c.child not in (28, 29, 30) or not isinstance(c, Shot)
                   or c.hit["height"] & 4 for c in ready)
            or any(p.native.cpu.mem_read(p.actor + 0x33F, 1)[0] for p in batch.pair)
            or not _disjoint(batch.scene, point, target)):
        return ordinary()
    batch.tested = True
    waiting.append((point, target, batch, ready))


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_point_projectile", False):
        return
    create, original, replay = scene.participants, scene.native_contact, scene.replay
    waiting = []

    def participants(*args):
        waiting.clear()
        pair = create(*args)
        for point in pair:
            if point.tables.arguments[2] != "peacock":
                continue
            # Capture the per-scene batch by its existing child clock. Other
            # adapters also wrap that clock as a partial with a prior clock.
            fn = point.tick_children
            while isinstance(fn, partial):
                manager = getattr(fn.func, "__self__", None)
                if isinstance(manager, _Batch):
                    manager.contacts = partial(_schedule, manager, manager.contacts, waiting)
                    return pair
                fn = fn.args[-1]
            raise UnsupportedTransition("Peacock projectile batch not found")
        return pair

    def contact(source, target):
        result = original(source, target)
        if waiting and waiting[0][0] is source and waiting[0][1] is target:
            _, _, batch, shots = waiting.pop()
            if result is not None:
                raise UnsupportedTransition("unexpected point contact with pending summons")
            for shot in shots:
                hit = scene.native_contact(shot, target)
                if hit is None:
                    continue
                if hit == "capture":
                    raise UnsupportedTransition("unexpected summon capture")
                shot.pause = int(shot.slot(0x34))
                shot.connected = True
                batch.hits += int(not hit)
                batch.blocks += int(hit)
                break
        return result

    def paired(*args, **kwargs):
        for row in replay(*args, **kwargs):
            if waiting:
                raise UnsupportedTransition("missing ordinary point contact before summons")
            yield row

    scene.participants, scene.native_contact, scene.replay = participants, contact, paired
    scene._point_projectile = True


# Windows workers reimport the entry point as __mp_main__. Opt into the
# extension only here, leaving all historical runner and cache keys intact.
if __name__ in ("__main__", "__mp_main__"):
    import roster_native
    import roster_point_projectile

    roster_native.install()
    runner = roster_native.runner
    if roster_point_projectile not in runner.SCENE_FIXES:
        runner.SCENE_FIXES = (roster_point_projectile, *runner.SCENE_FIXES)
    if __name__ == "__main__":
        raise SystemExit(runner.main())
