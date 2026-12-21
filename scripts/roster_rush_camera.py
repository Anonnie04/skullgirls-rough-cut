"""Supply Double's Rush Hour record flags to the original camera tracker."""

from functools import partial
import struct

from filia_reference import UnsupportedTransition


CHARACTERS = frozenset({"double"})
_MOVES = frozenset((185, 186, 187))


def affects(case, frames=None, reason=None):
    if case.get("character") not in CHARACTERS:
        return False
    if not frames or any(case.get(k) in _MOVES for k in ("source", "expected_move", "primary_target")):
        return True
    fields = ("move", "p2_move") if case["opponent"] == "double" else (
        ("move",) if case["player"] == 1 else ("p2_move",))
    return any(row[key] in _MOVES for row in frames for key in fields)


def _camera_bits(native, flags):
    """Run the FOIT loader's third-byte conversion on an empty record."""
    from unicorn.x86_const import UC_X86_REG_EDI, UC_X86_REG_ESP

    stack = native.stack - 0x800
    frame = stack + 0x80
    native.put(stack + 0x13, "B", flags)
    native.put(frame + 0x1b, "H", 0)
    native.cpu.reg_write(UC_X86_REG_EDI, frame)
    native.cpu.reg_write(UC_X86_REG_ESP, stack)
    native.run(0x44e3b7, 0x44e408)
    return native.cpu.mem_read(frame + 0x1b, 1)[0] & 0x60


def _update(viewport, pair, ordinary, snap):
    changes = []
    try:
        for body, point in zip(viewport.bodies, pair, strict=True):
            if point.tables.arguments[2] != "double" or point.current not in _MOVES:
                continue
            if point.holding or viewport.get(body + 0x334, "I")[0]:
                raise UnsupportedTransition("unexpected Rush Hour camera attachment")
            index, = struct.unpack("<i", viewport.cpu.mem_read(point.actor + 0x3a4, 4))
            frames = point.move["frames"]
            if not 0 <= index < len(frames):
                raise UnsupportedTransition("unknown Rush Hour camera record")
            # OriginalCamera.actor supplies a single ordinary record for
            # each body. Give that record the live point's camera bits.
            # 004A45C0 reads bit 5 before 0057F150 selects current or
            # saved XY. Slot A3 controls wall clipping independently.
            frame, = viewport.get(body + 0x1200, "I")
            if frame != body + 0x1300:
                raise UnsupportedTransition("unexpected camera record storage")
            changes.append((frame, bytes(viewport.cpu.mem_read(frame + 0x1b, 1))))
            flags = frames[index]["serialized_flags"] >> 16
            bits = _camera_bits(point.native, flags)
            viewport.put(frame + 0x1b, "B", bits)
            viewport.put(body + 0x28c, "f", point.slot(0xa3))
        return ordinary(snap)
    finally:
        for frame, old in changes:
            viewport.cpu.mem_write(frame + 0x1b, old)


def _apply(point, pair, ordinary, index):
    if point.current in _MOVES:
        viewport = point.viewport
        if not getattr(viewport, "_rush_camera", False):
            viewport.update = partial(_update, viewport, pair, viewport.update)
            viewport._rush_camera = True
    return ordinary(index)


def configure(oracle):
    scene = oracle.collision
    if getattr(scene, "_rush_camera", False):
        return
    make = scene.participants

    def participants(*args):
        pair = make(*args)
        for point in pair:
            if point.tables.arguments[2] in CHARACTERS:
                point.apply_record = partial(_apply, point, pair, point.apply_record)
        return pair

    scene.participants = participants
    scene._rush_camera = True
