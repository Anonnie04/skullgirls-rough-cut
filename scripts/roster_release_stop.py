"""Apply the victim's original freeze scan after Umbrella releases a point throw."""

from filia_reference import UnsupportedTransition


CHARACTERS = frozenset({"umbrella"})


def affects(case, frames=None, reason=None):
    """Include throw controls, previous captures and incomplete throw attempts."""
    if case.get("character") not in CHARACTERS:
        return False
    if not frames or case.get("category") == "throw" or case.get("intent") in ("throw", "tech"):
        return True
    prefix = "" if case.get("player") == 1 else "p2_"
    return any(row.get(prefix + "holding") or row.get(prefix + "move") in (189, 199)
               for row in frames)


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_release_stop", False):
        return
    original = scene.capture

    def capture(owner, victim, hits, side):
        original(owner, victim, hits, side)
        link = owner.holding
        if link is None or owner.tables.arguments[2] not in CHARACTERS:
            return
        tick = link.tick

        def update(keys):
            if owner.holding or owner.current not in (189, 199) or victim.slot(0x34) <= 0:
                return tick(keys)
            # 0058C103 or 0058C1A8 visits the victim after the owner
            # unlinks, including when the owner is P2. The real action
            # reaches 00499A9E before the ordinary stun scan at 00498ED1.
            if (victim.slot(0x0a) or victim.slot(0x3a) or
                    scene.cpu.mem_read(victim.actor + 0x340, 1)[0]):
                raise UnsupportedTransition("unsupported point release during suppression")
            scene.freeze(victim, keys)

        link.tick = update

    scene.capture = capture
    scene._release_stop = True
