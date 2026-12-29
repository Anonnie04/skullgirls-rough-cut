"""Observe original command-grab handoffs, including earned Raging Dragon."""
import roster_command_reference
import roster_spawn_scene
from filia_reference import UnsupportedTransition, _Throw
from roster_special_capture import _pointer, _edges
from functools import partial


def _frame(owner, ordinary, frame, *, variant=False):
    # 0049DD30 reads the selected record's sprite pointer. Sprite 1 is
    # the hidden sprite, not a request to retain the preceding pose.
    # Its empty anchors matter while Raging Dragon scales the owner.
    if owner.current == 292 and not variant and frame['sprites'][1] == 1:
        owner.pose = 1
    return ordinary(frame, variant=variant)


def configure(oracle):
    roster_command_reference.configure(oracle)
    # These are the original Raging Dragon flame/Leviathan actors. Their
    # native clocks retain their parent and captured-target relationships.
    roster_spawn_scene.ROOTS['squigly'] = tuple(dict.fromkeys(
        (*roster_spawn_scene.ROOTS['squigly'], 91, 92, 36, 89)))
    # Vampire emits the same non-striking blood objects as Sekhmet.
    # Run their original owner-health writes and descendant clocks too.
    roster_spawn_scene.ROOTS['eliza'] = tuple(dict.fromkeys(
        (*roster_spawn_scene.ROOTS['eliza'], 65)))
    scene = oracle.collision
    previous = scene.capture
    create = scene.participants

    def participants(*args, **kwargs):
        pair = create(*args, **kwargs)
        for owner in pair:
            if owner.tables.arguments[2] == 'squigly':
                owner.apply_frame = partial(_frame, owner, owner.apply_frame)
        return pair

    def capture(owner, target, hits, side):
        if owner.tables.arguments[2] == 'painwheel' and owner.current in (185, 187, 189, 191, 192, 194, 195, 197, 198):
            source = owner.current
            if (owner.holding or target.holding or _pointer(owner, 0x338) != target.actor
                    or _pointer(target, 0x334) != owner.actor):
                raise UnsupportedTransition('Unconfirmed Painwheel Buer capture')
            # The contact has already executed 004A0F82 on both bodies.
            # Run its real catch links and throw records through _Throw.
            _Throw(scene, owner, target, hits, side)
            expected = {185: 186, 187: 188, 189: 190, 191: 193, 192: 193,
                        194: 196, 195: 196, 197: 199, 198: 199}[source]
            if owner.current != expected:
                raise UnsupportedTransition('Unexpected Painwheel Buer successor')
            return
        if owner.tables.arguments[2] == 'beowulf' and owner.current in (238, 254):
            source = owner.current
            if (owner.holding or target.holding or _pointer(owner, 0x338) != target.actor
                    or _pointer(target, 0x334) != owner.actor):
                raise UnsupportedTransition('Unconfirmed Beowulf super capture')
            # 004A0F82 has linked the actual airborne/grounded recipient.
            # Preserve the same viewport publication as RushGrab; the
            # original selector and catch records choose the grab mode.
            owner.select = partial(_edges, owner, owner.select)
            _Throw(scene, owner, target, hits, side)
            if owner.current != {238: 240, 254: 255}[source]:
                raise UnsupportedTransition('Unexpected Beowulf super-grab successor')
            return
        if owner.tables.arguments[2] == 'marie' and owner.current == 192:
            if (owner.holding or target.holding or _pointer(owner, 0x338) != target.actor
                    or _pointer(target, 0x334) != owner.actor):
                raise UnsupportedTransition('Unconfirmed Marie super capture')
            _Throw(scene, owner, target, hits, side)
            if owner.current != 193:
                raise UnsupportedTransition('Unexpected Marie super-grab successor')
            return
        if owner.tables.arguments[2] == 'eliza' and owner.current in (255, 256):
            if (owner.holding or target.holding or _pointer(owner, 0x338) != target.actor
                    or _pointer(target, 0x334) != owner.actor):
                raise UnsupportedTransition('Unconfirmed vampire capture')
            _Throw(scene, owner, target, hits, side)
            if owner.current != 257:
                raise UnsupportedTransition('Unexpected vampire successor')
            return
        if owner.tables.arguments[2] != 'squigly' or owner.current != 290:
            return previous(owner, target, hits, side)
        if (owner.move['name'] != 's.RagingDragon_Loop' or owner.holding or target.holding
                or _pointer(owner, 0x338) != target.actor
                or _pointer(target, 0x334) != owner.actor):
            raise UnsupportedTransition('Unconfirmed Raging Dragon capture')
        # The caller has executed original 004A0F82. _Throw checks the
        # original victim definition, then lets 0049876D select the catch.
        _Throw(scene, owner, target, hits, side)
        if owner.current != 292 or owner.move['name'] != 's.RagingDragon_Grab':
            raise UnsupportedTransition('Unexpected Raging Dragon successor')

    scene.participants = participants
    scene.capture = capture
