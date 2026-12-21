"""Retain the local camera correction during a Robo-Fortune s.HK wallsplat."""

from functools import cache
import hashlib
from pathlib import Path

from filia_reference import _Projectile, UnsupportedTransition
import roster_wall_impact as wall


CHARACTERS = frozenset({"robofortune"})


@cache
def _check_motion():
    # The independent Robo-Fortune bank fingerprints this adapter.
    # Also pin the live actor step shared with the air-throw fixture.
    digest = hashlib.sha256(Path(wall.__file__).read_bytes()).hexdigest()
    if digest != "8830745bf650c7234ebbc04b40f4019b397a10e193e109ce1f63ec5e600ade54":
        raise RuntimeError("Recheck the live wallsplat step and update its dependency hash")


def affects(case, frames=None, reason=None):
    _check_motion()
    if case.get("character") not in CHARACTERS:
        return False
    if not frames or any(case.get(k) == 115 for k in
                         ("source", "source_move", "primary_target", "expected_move")):
        return True
    fields = ("move", "p2_move") if case["opponent"] == "robofortune" else (
        ("move",) if case["player"] == 1 else ("p2_move",))
    return any(row[k] == 115 for row in frames for k in fields)


def configure(oracle):
    _check_motion()
    scene = oracle.collision
    if getattr(scene, "_robo_wall", False):
        return
    strike = scene.native_contact

    def contact(source, target):
        result = strike(source, target)
        if (result is False and not isinstance(source, _Projectile) and source.current == 115
                and source.tables.arguments[2] == "robofortune"
                and not getattr(target, "_wall_impact", False)):
            # The normal displacement fixture uses a temporary actor.
            # Run the existing live victim step for Wallsplat_Fly so that
            # 0049C93F/0049C985 publish 13 for the next selection pass.
            if source.move["name"] != "s.HK" or target.holding:
                raise UnsupportedTransition("unexpected s.HK wall reaction")
            wall._bind(target)
            target._wall_impact = True
        return result

    scene.native_contact = contact
    scene._robo_wall = True
