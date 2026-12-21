"""Run a released point's own stop scan after a measured scripted throw."""

from filia_reference import UnsupportedTransition


# Owner move at the release marker, after the negative victim selector.
_RELEASES = {"marie": (140,), "painwheel": (150, 164), "peacock": (150,), "valentine": (163,)}
CHARACTERS = frozenset(_RELEASES)


def affects(case, frames=None, reason=None):
    """Remeasure attempts and earlier captures, including supers and cancels."""
    if case.get("character") not in CHARACTERS:
        return False
    if not frames or case.get("category") == "throw":
        return True
    return any(row.get("holding") or row.get("p2_holding") for row in frames)


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_point_release", False):
        return
    capture = scene.capture

    def on_capture(owner, victim, hits, side):
        capture(owner, victim, hits, side)
        link = owner.holding
        moves = _RELEASES.get(owner.tables.arguments[2])
        if link is None or not moves:
            return
        attached = link.tick

        def tick(keys):
            if owner.holding or owner.current not in moves or victim.slot(0x34) <= 0:
                return attached(keys)
            # 0058C0A1 saves the link before the owner acts. Once unlinked,
            # the victim is still visited at 0058C103 or 0058C1A8. Its own
            # 00499A9E consumes one tick before the ordinary stun scan.
            if victim.slot(0x0a) or victim.slot(0x3a) or scene.cpu.mem_read(victim.actor + 0x340, 1)[0]:
                raise UnsupportedTransition("unexpected suppression at point release")
            scene.freeze(victim, keys)

        link.tick = tick

    scene.capture = on_capture
    scene._point_release = True
