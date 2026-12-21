"""Bind Flatline's last-hit helper and its installed point-only contact test."""

from functools import partial

from filia_reference import UnsupportedTransition


CHARACTERS = frozenset(("valentine",))
_FINAL = (221, 225)


def affects(case, frames=None, reason=None):
    if case.get("character") not in CHARACTERS:
        return False
    field = "move" if case["player"] == 1 else "p2_move"
    return not frames or any(f[field] in (220, 224, *_FINAL) for f in frames)


def _frame(point, original, frame, *, variant=False):
    if point.current in _FINAL and frame["spawns"]:
        rest = []
        for spawn in frame["spawns"]:
            if spawn["child"] != 42:
                rest.append(spawn)
                continue
            manager = point.spawn_objects
            if manager.owner is not point or manager.spawn(point, spawn) is None:
                raise UnsupportedTransition("unbound last-hit helper")
        frame = dict(frame, spawns=rest)
    return original(frame, variant=variant)


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_flatline", False):
        return
    create = scene.participants
    previous = scene._spawn_contacts.prepare

    def prepare(source, target, hit):
        if (hasattr(source, "tables") and source.tables.arguments[2] == "valentine" and
                source.current in _FINAL and hit["hit_flags"] & 4):
            # Reuse roster_contacts' native predicate packer. This is a
            # point-only test with no child request at the contact site.
            if hit["child_on_hit"] != -2 or hit["scripts"][2:] != [
                    [[17, True, [1, 27], [0, 0], [0, 0]]], []]:
                raise UnsupportedTransition("unexpected Flatline strike predicate")
            return source
        return previous(source, target, hit)

    def participants(*args):
        pair = create(*args)
        for point in pair:
            if point.tables.arguments[2] in CHARACTERS:
                point.apply_frame = partial(_frame, point, point.apply_frame)
        return pair

    scene.participants = participants
    scene._spawn_contacts.prepare = prepare
    scene._flatline = True
