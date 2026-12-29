"""Bind point-strike predicates and post-contact requests to the pinned x86 evaluator."""

import struct

from filia_reference import UnsupportedTransition
from original_floor import bits


# Move with the live descriptor at the first W21 stop. Annie 192 retains
# the descriptor installed by DestructionPillar 191.
MOVES = {
    "annie": (192, 207),
    "beowulf": (128, 238),
    "bigband": (127, 160, 161, 162, 170, 173, 174, 176, 194),
    "blackdahlia": (205, 250),
    "cerebella": (178, 229),
    "double": (146,),
    "eliza": (231, 238, 243),
    "marie": (158,),
    "painwheel": (189, 226),
    "robofortune": (111, 115, 124),
    "squigly": (125, 132, 233, 286),
    "umbrella": (143, 210, 226),
    "valentine": (220, 224, 238, 250),
}
CHARACTERS = frozenset(MOVES)


def affects(case, frames, reason):
    """Only a previously stopped point descriptor can enter this adapter."""
    return bool(reason) and any(
        reason.endswith(f"conditional or capture descriptor in move {i}")
        for i in MOVES.get(case["character"], ()))


def _pack(native, descriptor, hit):
    # FUN_004918f0 follows 36-byte nodes in source order. FUN_0049e470
    # supplies the recipient as ECX both at 0049ee78 and at 004a1205.
    tests, on_hit = hit["scripts"][2:4]
    # The beam hitspark has an explicit index and an empty on-hit
    # predicate. 004A11EF branches directly to the request in this case.
    unconditional = (hit["child_on_hit"] == 30 and hit["hit_flags"] in (19, 23) and not on_hit)
    if (bool(tests) != bool(hit["hit_flags"] & 4)
            or not unconditional and bool(on_hit) != bool(hit["hit_flags"] & 16)
            or 0x80 + 36 * (len(tests) + len(on_hit)) > 0x340):
        raise UnsupportedTransition("unexpected contact predicate chain")
    cursor = descriptor + 0x80
    native.put(descriptor + 0x0a, "h", hit["child_on_hit"])
    for offset, sequence in ((0x24, tests), (0x28, on_hit)):
        native.put(descriptor + offset, "I", cursor if sequence else 0)
        for i, (op, comparison, left, other, right) in enumerate(sequence):
            if (not comparison or op not in (16, 17, 18, 19, 20, 21, 22, 23, 32, 33)
                    or other != [0, 0] or (left[0] not in (1, 17, 160) and left != [129, 174]) or right[0] not in (0, 1, 17, 36)):
                raise UnsupportedTransition("unmodeled contact predicate")
            following = cursor + 36 if i + 1 < len(sequence) else 0
            native.put(cursor, "9I", *left, *other, *right, 1, following, op)
            cursor += 36


def _local_palette(child, boxes):
    """Only the invisible color controller, with no descendants or combat writes."""
    if len(child["moves"]) != 1 or child["moves"][0]["name"] != "OnlyState":
        return False

    def safe(node):
        if isinstance(node, dict):
            if node.get("hit") or node.get("spawns") or node.get("sounds"):
                return False
            if "sprites" in node:
                pose = node["sprites"][1]
                if pose > 1 or (pose and any(boxes[pose - 1])):
                    return False
            return all(map(safe, node.values()))
        if isinstance(node, list):
            if len(node) == 5 and type(node[1]) is bool:
                op, comparison, left, other, dest = node
                if left[0] not in (0, 1, 32, 129) or other[0] not in (0, 1):
                    return False
                if comparison:
                    return op in (17, 18, 21, 23) and dest[0] in (0, 36)
                # 1b reads an RGB channel. No random, collision, flag
                # publication, scene, meter, target or owner writes.
                return op in (1, 2, 3, 4, 27) and (dest == [32, bits(2)] or
                    (dest[0] == 1 and dest[1] in (99, 100, 101, 102, 103, 104, 105, 106,
                                                  129, 139, 160, 161, 166, 168, 58)))
            return all(map(safe, node))
        return True

    return safe(child)


def _sound_stun(source, child):
    """Require the paired manager's geometry audit and purely local emitters."""
    from roster_animation_flags import _expressions, _parts

    manager = getattr(source, "paired_children", None)
    if manager is None or manager.owner is not source or child not in (27, 28, 29):
        return False
    for index in {child, 27}:
        if index not in source.tables.paired_children:
            return False
        body = source.fighter["children"][index]
        moves = body["moves"]
        if len(moves) != 1 or moves[0]["name"] != "SoundStunFX_Start":
            return False
        if any(s["child"] != 27 for part in _parts(moves) for s in part["spawns"]):
            return False
        for op, test, a, b, dest in _expressions(body):
            if op not in (1, 2, 3, 4, 5, 9, 10, 11, 12, 17, 18, 19, 20):
                return False
            if not test and dest[0] != 1:
                return False
            for arg in ((a, b, dest) if test else (a, b)):
                # The only nonlocal operands copy the parent's particle
                # count and mode into the next child's initializer.
                if arg[0] not in (0, 1, 4) and arg not in ([145, 168], [145, 175]):
                    return False
    return True


def _emit_sound_stun(source, target, child, position):
    """Enter all immediately emitted descendants after the outer x86 call."""
    from unicorn.x86_const import UC_X86_REG_EBP, UC_X86_REG_ESI

    manager = source.paired_children
    first = len(manager.children)
    manager.spawn(source, dict(child=child, flags=2, x=0, y=0, script=[]))
    root = manager.children[first]
    # 004a1211 passes absolute integer world coordinates. Run the absolute
    # branch of FUN_0049a260 in place of the usual facing-relative offset.
    n = root.native
    n.put(n.entity + 0x2fc, "ii", 0, 0)
    n.put(n.stack + 0x10, "ii", *position)
    n.cpu.reg_write(UC_X86_REG_ESI, n.entity)
    n.cpu.reg_write(UC_X86_REG_EBP, n.stack)
    n.run(0x49a3d4, 0x49a406)
    x, y = n.get(0x328, "ff")
    root.x, root.y, root.support = x, y - n.floor, int(y <= n.floor)

    # 0049a62b calls 00498ae0 with both update options zero. Its marker
    # loop at 00498e88 enters the newborn immediately, before the next
    # movement update. The live list can grow recursively, up to LIMIT.
    while first < len(manager.children):
        body = manager.children[first]
        body.native.put(body.actor + 0x2e0, "I", target.actor)
        body.enemy_x = source.enemy_x
        body.animate()
        first += 1


def _eliza_disjoint(scene, source, target, hit):
    """Only a separated axe or cartouche can be measured without the blood manager."""
    guard = [[21, True, [1, 0x1b], [0, 0], [0, 0]],
             [18, True, [1, 7], [0, 0], [0, 0]],
             [17, True, [1, 0x40], [0, 0], [0, 0]]]
    if (hit["hit_flags"] != 27 or hit["child_on_hit"] != 65 or
            hit["scripts"][2:] != [[], guard]):
        raise UnsupportedTransition(f"unexpected Sekhmet descriptor in move {source.current}")
    attacks = scene.world(source, 0)
    hurts = scene.world(target, 1)
    # Native rectangles are top, bottom, left, right with Y increasing
    # upwards. Reject even edge contact. An empty list is not itself
    # evidence of a miss. The original's zero return is required below.
    for top, bottom, left, right in attacks:
        for high, low, start, end in hurts:
            if not (right < start or end < left or top < low or high < bottom):
                raise UnsupportedTransition(f"Sekhmet blood contact in move {source.current}")


def configure(oracle):
    """Extend one measured worker. Other strikes retain the ordinary packer."""
    from unicorn import UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX, UC_X86_REG_EIP

    scene = oracle.collision
    if getattr(scene, "_roster_contacts", False):
        return
    ordinary = scene.native_contact
    native = scene.native
    # The fast adapter maps the scratch arena but keeps this same CPU.
    cpu = getattr(scene.cpu, "cpu", scene.cpu)
    pending = None
    installed = False
    emission = receiver = None
    miss_only = confirmed = False

    def bind(raw, address, size, data):
        nonlocal installed
        if pending is None:
            return
        source, hit = pending
        descriptor, = struct.unpack("<I", raw.mem_read(source.actor + 0x378, 4))
        if (installed or raw.reg_read(UC_X86_REG_ECX) != source.actor or
                descriptor != source.actor + 0xc00):
            raise RuntimeError("Unexpected point descriptor at contact entry")
        _pack(native, descriptor, hit)
        installed = True

    def geometry_result(raw, address, size, data):
        nonlocal confirmed
        if not miss_only:
            return
        # 0049EBC9 branches to 0049EBD2 when the original found overlap.
        # Stop there, before contact effects or the incoming 0x81 writes.
        if address != 0x49ebcd or raw.reg_read(UC_X86_REG_EAX) & 255:
            raise UnsupportedTransition("Sekhmet contact needs last-contact state")
        confirmed = True

    def request(raw, address, size, data):
        nonlocal emission
        # 004a1211 is reached only after the engine accepts the strike and
        # its optional spawn predicate. Stop before handing off to the scene.
        if pending is None or not installed:
            raise UnsupportedTransition("unbound post-contact callback")
        source, hit = pending
        if receiver is not None:
            if emission is not None:
                raise UnsupportedTransition("multiple post-contact requests")
            # Save the hit-time recipient before reaction scripts run.
            # Wait for the outer Unicorn call before entering any child.
            position = struct.unpack("<2i", raw.mem_read(scene.scratch + 0x4100, 8))
            emission = receiver.capture(raw, position)
            raw.reg_write(UC_X86_REG_EIP, 0x4a1267)
            return
        name, child = source.tables.arguments[2], hit["child_on_hit"]
        if ((name, child) in (("robofortune", 72), ("valentine", 69)) and
                _local_palette(source.fighter["children"][child], source.tables.boxes)):
            # Only the two point actors are observed. No color-controller
            # lifetime or appearance is inferred from this point replay.
            raw.reg_write(UC_X86_REG_EIP, 0x4a1267)
            return
        if name == "bigband" and _sound_stun(source, child):
            if emission is not None:
                raise UnsupportedTransition("multiple post-contact requests")
            # No nested emulation inside a Unicorn callback. Only queue the
            # exact arguments at the native call site and resume success.
            emission = child, struct.unpack("<2i", raw.mem_read(scene.scratch + 0x4100, 8))
            raw.reg_write(UC_X86_REG_EIP, 0x4a1267)
            return
        raise UnsupportedTransition(f"{name} post-contact child {child} in move {source.current}")

    cpu.hook_add(UC_HOOK_CODE, bind, begin=0x49e470, end=0x49e470)
    cpu.hook_add(UC_HOOK_CODE, geometry_result, begin=0x49ebcd, end=0x49ebd2)
    cpu.hook_add(UC_HOOK_CODE, request, begin=0x4a1211, end=0x4a1211)

    def contact(source, target):
        nonlocal pending, installed, emission, receiver, miss_only, confirmed
        hit = source.hit
        extension = getattr(scene, "_spawn_contacts", None)
        extra = extension.prepare(source, target, hit) if extension is not None else None
        if extra is None and (not hasattr(source, "tables") or
                              source.current not in MOVES.get(source.tables.arguments[2], ())):
            return ordinary(source, target)
        # Recovery can retain an ordinary descriptor with no blood child.
        # Only the actual child-65 strike needs the disjoint blood fixture.
        eliza = (extra is None and source.tables.arguments[2] == "eliza"
                 and source.current in (231, 238) and hit["child_on_hit"] != -2)
        if not eliza and not hit["hit_flags"] & 4 and hit["child_on_hit"] == -2:
            return ordinary(source, target)
        if pending is not None:
            raise UnsupportedTransition("nested point contact")
        if eliza:
            _eliza_disjoint(scene, source, target, hit)
        # The ordinary single-hit fixture supplies a placeholder reserve
        # number. The original roster loop clears it on the active fighter
        # before assigning reserves at 0058d469 and 0058d49b.
        if hit["child_on_hit"] != -2:
            if target.slot(0x1b) != 1:
                raise UnsupportedTransition("non-point spawn recipient")
            cpu.reg_write(UC_X86_REG_EDX, target.actor)
            native.run(0x58d43c, 0x58d443)

        # Reuse the base scalar, geometry and incoming-script setup. Its
        # scalar packer ignores bit 2 (the predicate presence marker). The
        # entry hook restores both lists and the exact child index before
        # the very first instruction executes, including on misses.
        pending, installed = (source, hit), False
        receiver = extra
        miss_only, confirmed = eliza, False
        source.hit = dict(hit, child_on_hit=-2, hit_flags=hit["hit_flags"] & ~4)
        try:
            result = ordinary(source, target)
            if not installed:
                raise RuntimeError("Point descriptor missed native contact entry")
            if miss_only and (result is not None or not confirmed):
                raise UnsupportedTransition("unconfirmed Sekhmet miss")
            if emission is not None and receiver is not None:
                if type(result) is not bool:
                    raise UnsupportedTransition("spawn request without a strike")
                receiver.enter(emission)
            elif emission is not None:
                if result is not False:
                    raise UnsupportedTransition("post-contact request without an unblocked strike")
                _emit_sound_stun(source, target, *emission)
            return result
        finally:
            miss_only = confirmed = False
            emission = receiver = None
            source.hit = hit
            pending = None

    scene.native_contact = contact
    scene._roster_contacts = True
