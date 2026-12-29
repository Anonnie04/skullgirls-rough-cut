"""Original point-move category changes and grounded Sekhmet strikes."""

from functools import cache, partial
import hashlib
from pathlib import Path
import struct

from filia_reference import UnsupportedTransition
import roster_categories as categories
from roster_spawn_scene import _Request


CHARACTERS = frozenset({"eliza", "cerebella"})
# Move index, name, dynamic tag, result slot, allowed opcodes. Other callbacks
# (including the burst variants in both decks) retain the ordinary stop.
_RULES = {
    "eliza": {
        178: ("s.Twirl_M", 0x7714004E, 0x3A, (118, 119)),
        207: ("s.Sek_Summon", 0xEB2C76F8, 0x3A, (118,)),
    },
    "cerebella": {185: ("s.Cerecopter", 0x69A3DCA5, 0x92, (118,))},
}


@cache
def _check_layout():
    # The cached reference bank fingerprints this file. Pin its registry
    # layout dependency too, including the original dispatcher guard.
    digest = hashlib.sha256(Path(categories.__file__).read_bytes()).hexdigest()
    if digest != "3ce906235caf1cff82f0449d4596e7ceece7375b74f5e214034c757d6daa26db":
        raise RuntimeError("Recheck the native category registry layout and update its dependency hash")


def affects(case, frames, reason):
    _check_layout()
    if (case.get("character") == "eliza" and case.get("opponent") == "filia"
            and (reason or "").endswith(", Sekhmet blood contact in move 226")):
        return True
    return any((reason or "").endswith(", character callback in " + rule[0])
               for rule in _RULES.get(case.get("character"), {}).values())


def _template(points):
    # The existing Annie/Marie map may already be live in a mixed worker.
    # Relocate this small, empty map into the first participant's own bank.
    # Its only nonpointer words are tree flags, counts and external actor
    # and move keys. None of those may alias the registry address range.
    keys = {p.actor: [p.tables.definitions[i] for i in _RULES[p.tables.arguments[2]]]
            for p in points}
    first = categories.BASE
    if any(first <= key < first + categories.SIZE
           for actor, definitions in keys.items() for key in (actor, *definitions)):
        raise UnsupportedTransition("category registry aliases an actor or move")
    image, head, count = categories._registry(keys)
    base = points[0].tables.allocate(len(image))
    words = bytearray(image)
    for index, (value,) in enumerate(struct.iter_unpack("<I", image)):
        if first <= value <= first + len(image):
            struct.pack_into("<I", words, index * 4, base + value - first)
    return base, bytes(words), base + head - first, count


def _dispatch(point, ordinary, install, script):
    changes = [row for row in script if row[0] >= 118]
    if not changes:
        return ordinary(script)
    rule = _RULES[point.tables.arguments[2]].get(point.current)
    if (not rule or point.move["name"] != rule[0] or point.slot(0x27) != point.current
            or any(op not in rule[3] or test or left != [1, 0x27] or other != [36, rule[1]]
                   or dest != [1, rule[2]] for op, test, left, other, dest in changes)):
        raise UnsupportedTransition(f"character callback in {point.move['name']}")
    install()
    # Keep surrounding assignments in the same original linked list.
    categories._dispatch(point, script)
    if point.current == 207:
        point._sek_summon = True


def _descriptor(scene, source, target):
    hit = source.hit
    guards = [[21, True, [1, 27], [0, 0], [0, 0]], [18, True, [1, 7], [0, 0], [0, 0]]]
    if source.current == 217:
        guards.append([17, True, [129, 174], [0, 0], [0, 0]])
    guards.append([17, True, [1, 64], [0, 0], [0, 0]])
    if (hit["child_on_hit"] != 65 or hit["hit_flags"] != 27 or hit["scripts"][2:] != [[], guards]
            or target.slot(0x1b) != 1):
        raise UnsupportedTransition(f"unexpected Sekhmet descriptor in move {source.current}: {hit['child_on_hit']}, {hit['hit_flags']}, {hit['scripts'][2:]}, recipient {target.slot(0x1b)}")
    attacks, hurts = scene.world(source, 0), scene.world(target, 1)
    for top, bottom, left, right in attacks:
        for high, low, start, end in hurts:
            if not (right < start or end < left or top < low or high < bottom):
                return None
    return guards


class _Blood(_Request):
    """Observe the original child-65 request and its resulting birth state."""
    entered = False

    def _birth_inputs(self):
        # Blood_Init reads the move category and owner count. The first
        # Blood_Fly_Loop also reads the timer and two owner flags.
        return ([self.source.slot(i) for i in (0x27, 0x8b, 0x43, 0x4d, 0x4e)],
                bytes(self.source.native.cpu.mem_read(0xc5efe4, 4)))

    def capture(self, raw, position):
        # 004A1211, before the incoming script uses last-contact life.
        origin, = struct.unpack("<I", raw.mem_read(self.target.actor + 0x2e0, 4))
        if origin != self.source.actor or (self.source.slot(0x8b) and not getattr(self.source, '_resource_blood', False)):
            raise UnsupportedTransition("unexpected blood owner or existing drop")
        self.previous_drops = self.source.slot(0x8b)
        self.at_request = self._birth_inputs()
        return super().capture(raw, position)

    def enter(self, request):
        if self.at_request != self._birth_inputs():
            raise UnsupportedTransition("changed blood birth inputs during reaction")
        existing = tuple(self.manager.live)
        super().enter(request)
        added = [child for child in self.manager.live if child not in existing]
        if (self.source.slot(0x8b) != self.previous_drops + 1 or len(added) != 1
                or added[0].child != 65 or added[0].current != 1):
            raise UnsupportedTransition("unexpected blood birth state")
        self.entered = True


def _install_strikes(scene):
    """Require both strict box separation and a miss in FUN_0049E470."""
    from unicorn import UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_EAX, UC_X86_REG_ECX, UC_X86_REG_EDX

    ordinary, n = scene.native_contact, scene.native
    cpu = getattr(scene.cpu, "cpu", scene.cpu)
    pending = None
    installed = confirmed = False
    receiver = None
    hooks = scene._spawn_contacts
    prepare = hooks.prepare

    def request(source, target, hit):
        if receiver is not None and source is receiver.source and target is receiver.target:
            return receiver
        return prepare(source, target, hit)

    hooks.prepare = request

    def enter(raw, address, size, data):
        nonlocal installed
        if pending is None:
            return
        source, tests = pending
        descriptor, = struct.unpack("<I", raw.mem_read(source.actor + 0x378, 4))
        if (installed or raw.reg_read(UC_X86_REG_ECX) != source.actor or
                descriptor != source.actor + 0xC00):
            raise UnsupportedTransition("unbound Sekhmet descriptor")
        # Restore the optional blood request before the first instruction.
        # The stab also inspects last-contact slot AE. No request or
        # last-contact script may actually execute in a separated replay.
        cursor = descriptor + 0x80
        n.put(descriptor + 0x0A, "h", 65)
        n.put(descriptor + 0x28, "I", cursor)
        for i, (op, _, left, other, right) in enumerate(tests):
            following = cursor + 36 if i + 1 < len(tests) else 0
            n.put(cursor, "9I", *left, *other, *right, 1, following, op)
            cursor += 36
        installed = True

    def geometry(raw, address, size, data):
        nonlocal confirmed
        if pending is None:
            return
        if not installed or address != 0x49EBCD or raw.reg_read(UC_X86_REG_EAX) & 255:
            raise UnsupportedTransition("Sekhmet blood contact needs last-contact state")
        confirmed = True

    cpu.hook_add(UC_HOOK_CODE, enter, begin=0x49E470, end=0x49E470)
    cpu.hook_add(UC_HOOK_CODE, geometry, begin=0x49EBCD, end=0x49EBD2)

    def strike(source, target):
        nonlocal pending, installed, confirmed, receiver
        if (not getattr(source, "_sek_summon", False) or
                (source.current not in (217, 220, 226, 231) and not getattr(source, "_resource_blood", False))
                or source.hit["child_on_hit"] == -2):
            return ordinary(source, target)
        if pending is not None or receiver is not None:
            raise UnsupportedTransition("nested Sekhmet contact")
        tests = _descriptor(scene, source, target)
        if tests is None:
            # An accepted child needs the original predicate result, the
            # hit-time recipient and a fresh seeded scene. Keep other
            # overlaps, guards and pre-existing blood outside this replay.
            manager = source.spawn_objects
            extended = getattr(source, '_resource_blood', False)
            if (manager.target is not target or (not extended and (
                    source.current != 226 or source.hit["damage"] != 1000
                    or target.tables.arguments[2] != "filia" or target.current != target.tables.stand
                    or target.last_keys or source.last_keys or manager.live or source.slot(0x8b)))):
                raise UnsupportedTransition(f"Sekhmet blood contact in move {source.current}")
            receiver = _Blood(manager, source, target, 65)
            try:
                result = ordinary(source, target)
                if result is not False or not receiver.entered:
                    raise UnsupportedTransition("unconfirmed Sekhmet blood request")
                return result
            finally:
                receiver = None
        # Original active point reserve index. Match roster_contacts' setup.
        cpu.reg_write(UC_X86_REG_EDX, target.actor)
        n.run(0x58D43C, 0x58D443)
        pending, installed, confirmed = (source, tests), False, False
        hit = source.hit
        source.hit = dict(hit, child_on_hit=-2)
        try:
            if ordinary(source, target) is not None or not installed or not confirmed:
                raise UnsupportedTransition("unconfirmed Sekhmet miss")
        finally:
            source.hit = hit
            pending = None

    scene.native_contact = strike


def configure(oracle):
    _check_layout()
    scene, native = oracle.collision, oracle.native
    if getattr(scene, "_action_categories", False):
        return
    create, templates = scene.participants, {}
    previous = None

    def participants(*args):
        nonlocal previous
        if previous is not None:
            native.cpu.mem_write(0xC60314, previous)
            previous = None
        pair = create(*args)
        points = [p for p in pair if p.tables.arguments[2] in CHARACTERS]

        def install():
            nonlocal previous
            if previous is not None:
                return
            key = tuple((p.actor, p.tables.index) for p in points)
            if key not in templates:
                templates[key] = _template(points)
            base, image, head, count = templates[key]
            previous = bytes(native.cpu.mem_read(0xC60314, 8))
            native.cpu.mem_write(base, image)
            native.put(0xC60314, "II", head, count)

        for point in points:
            point.dispatch = partial(_dispatch, point, point.dispatch, install)
        return pair

    scene.participants = participants
    _install_strikes(scene)
    scene._action_categories = True
