"""Point-only limits for audited animation effects and noncontact attacks."""

from filia_reference import UnsupportedTransition


# The second number is the child selected *on contact*. A confirmed miss
# cannot reach its spawn, regardless of what that child would have done.
ON_CONTACT = {"parasoul": {184: 66, 185: 66, 229: 66}, "umbrella": {244: 74, 245: 75}}
CHARACTERS = frozenset(ON_CONTACT)


def affects(character, reason):
    """Only these explicit stops can change in a previously cached trace."""
    if not reason:
        return False
    if character == "umbrella" and "umbrella child 42 in move " in reason:
        return True
    return any(reason.endswith(f"conditional or capture descriptor in move {move}")
               for move in ON_CONTACT.get(character, ()))


def _splash(table):
    """Check Umbrella's recursive j.HP splash, including script variants."""
    child = table.fighter["children"][42]
    if child["entity_name"] != "Umbrella_JUMP_HPS_FX":
        return False

    def safe(value):
        if isinstance(value, dict):
            if value.get("hit") or any(spawn["child"] != 42 for spawn in value.get("spawns", ())):
                return False
            if "sprites" in value:
                pose = value["sprites"][1]
                if pose and any(table.boxes[pose - 1]):
                    return False
            return all(map(safe, value.values()))
        if isinstance(value, list):
            if len(value) == 5 and type(value[1]) is bool:
                opcode, comparison, left, other, dest = value
                # No random draws, state writes outside the emitter,
                # scene callbacks, damage requests or input callbacks.
                if 4 in (left[0], other[0], dest[0]):
                    return False
                if comparison:
                    return opcode in (21, 22)
                return opcode in (1, 3, 5, 11) and dest[0] in (1, 32)
            return all(map(safe, value))
        return True

    return safe(child)


def _disjoint(scene, source, target):
    # FUN_0049E350 transforms the selected attack and hurt rectangles
    # using native actor position, scale and facing. Even touching edges
    # are left to the original unsupported-contact branch.
    attacks, hurts = scene.world(source, 0), scene.world(target, 1)
    return bool(attacks and hurts) and all(
        top < b or t < bottom or right < l or r < left
        for top, bottom, left, right in attacks for t, b, l, r in hurts)


def configure(oracle):
    scene = oracle.collision
    ordinary = scene.native_contact
    load = oracle.table

    def table(name):
        result = load(name)
        if name == "umbrella" and 42 not in result.visual and _splash(result):
            result.visual.add(42)
        return result

    def contact(source, target):
        hit = source.hit
        if hit["child_on_hit"] < 0 or not hasattr(source, "tables"):
            return ordinary(source, target)
        character = source.tables.arguments[2]
        if (ON_CONTACT.get(character, {}).get(source.current) != hit["child_on_hit"]
                or hit["hit_flags"] & 4 or not _disjoint(scene, source, target)):
            return ordinary(source, target)
        # 004A11C1 first reads the post-contact child at descriptor+0x0a
        # on the successful path only, after the overlap and strike logic.
        # The fixture cannot instantiate that child. Require both disjoint
        # native rectangles and a native miss before accepting any frame.
        source.hit = dict(hit, child_on_hit=-2)
        try:
            if ordinary(source, target) is not None:
                raise UnsupportedTransition(f"unexpected contact in move {source.current}")
        finally:
            source.hit = hit
        return None

    oracle.table = table
    scene.native_contact = contact
