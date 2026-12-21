"""Give Robo-Fortune's beam hitboxes access to their emitter's move categories."""

from functools import partial

from filia_reference import UnsupportedTransition


CHARACTERS = frozenset({"robofortune"})
_ROOTS = frozenset(range(162, 168))


def affects(case, frames=None, reason=None):
    """Recheck every ground and airborne laser, including misses."""
    if case.get("character") not in CHARACTERS:
        return False
    if not frames or any(case.get(key) in _ROOTS for key in
                         ("source", "source_move", "primary_target", "expected_move")):
        return True
    key = "move" if case.get("player") == 1 else "p2_move"
    return any(row.get(key) in _ROOTS for row in frames)


def _spawn(ordinary, carrier, request):
    body = ordinary(carrier, request)
    if body is not None and body.child in (33, 36):
        if carrier is not body.manager.owner:
            raise UnsupportedTransition("unexpected laser spawner")
        # 0049A2B2 obtains the actor from 005A83F0. Its constructor
        # 00495FAC passes 1 to 00491850, which stores it at +2D0.
        # Only the live emitters need this byte for 00491B43. The
        # existing deck and 91:27 resolver select the category and
        # original link for each beam hitbox, including its end clip.
        body.native.put(body.actor + 0x2d0, "B", 1)
    return body


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_laser_tags", False):
        return
    create = scene.participants

    def participants(*args):
        pair = create(*args)
        for manager in oracle.spawn_scene:
            if manager.name in CHARACTERS:
                manager.spawn = partial(_spawn, manager.spawn)
        return pair

    scene.participants = participants
    scene._laser_tags = True
