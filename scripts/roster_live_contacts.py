"""Observe original contact conditions without preparing a reaction or altering inputs."""

import struct


def point_state(point):
    """Record the move definition actually installed in the original actor."""
    pointer, = struct.unpack("<I", point.native.cpu.mem_read(point.actor + 0x2EC, 4))
    native_move = point.tables.indices[pointer]
    if native_move != point.current:
        raise ValueError("Live native move differs from the observed point")
    move = point.tables.moves[native_move]
    return dict(move=native_move, name=move["name"], categories=list(move["categories"]),
                x=point.x, y=point.y, support=point.support,
                support_slot=point.slot(5), life=point.slot(0x40))


def trace(oracle, case):
    """Return full public frames and the before/after state of real contacts.

    The existing oracle owns input, collision, reaction and child execution.
    This observer supplies no starting state or values to either implementation.
    """
    scene = oracle.collision
    contact = scene.native_contact
    frames, events = [], []

    def observe(source, target):
        before = point_state(target)
        outcome = contact(source, target)
        if outcome is not None:
            events.append(dict(tick=len(frames), blocked=bool(outcome), capture=outcome == "capture",
                               source_move=source.current, child=getattr(source, "child", None),
                               before=before, after=point_state(target)))
        return outcome

    scene.native_contact = observe
    try:
        for frame in oracle.run_case(case):
            frames.append(frame)
    finally:
        scene.native_contact = contact
    if len(frames) != len(case["frames"]):
        raise ValueError("Incomplete original live-contact replay " + case["id"])
    return frames, events
