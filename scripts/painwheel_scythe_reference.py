"""Scoped original capture continuation for legal Painwheel high Scythe controls.

The caller must hash-pin this helper in its fixture. Nothing is installed in the
general roster runner or its existing reference banks.
"""
import struct

from filia_reference import UnsupportedTransition, _Throw


def configure(oracle):
    scene = oracle.collision
    previous = scene.capture
    participants = scene.participants
    fields = scene.extra_fields
    pair, captures = [], []

    def create(*args):
        pair[:] = participants(*args)
        captures.clear()
        return tuple(pair)

    def capture(source, target, hits, side):
        if source.tables.arguments[2] != "painwheel" or source.current != 189:
            return previous(source, target, hits, side)
        native = source.native
        pointer = lambda point, offset: struct.unpack("<I", native.cpu.mem_read(point.actor + offset, 4))[0]
        if (source.move["name"] != "s.Scythe_H" or source.holding or target.holding or
                pointer(source, 0x338) != target.actor or pointer(target, 0x334) != source.actor):
            raise UnsupportedTransition("unlinked high Scythe capture")
        captures.append(dict(side=side, source=source.current, target_y=target.y,
                             target_vy=target.slot(0x9f), target_support=target.support,
                             target_stance=target.slot(0x3e)))
        # _Throw verifies the original victim definition, calls the original
        # selector, and runs native attachment, damage and release routines.
        _Throw(scene, source, target, hits, side)
        if source.current != 190 or source.move["name"] != "s.Scythe_H_Hit":
            raise UnsupportedTransition("unexpected high Scythe successor")

    scene.participants = create
    scene.capture = capture
    scene.extra_fields = lambda first, second: dict(fields(first, second), meter=first.slot(0x42),
                                                    p2_meter=second.slot(0x42))
    return pair, captures
