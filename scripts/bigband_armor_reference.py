"""Scoped native temporary incoming pass for legal Brass Knuckles armor hits."""
import struct

from filia_reference import UnsupportedTransition
from painwheel_armor_reference import temporary_incoming

BRASS = frozenset((180, 181, 182, 183, 185, 186, 187))


def configure(oracle):
    scene = oracle.collision
    participants = scene.participants
    holder = []

    def create(*args):
        pair = participants(*args)
        holder[:] = pair
        for point in pair:
            if point.tables.arguments[2] != "bigband":
                continue
            ordinary_frame, ordinary_animate = point.apply_frame, point.animate

            def frame(data, *, variant=False, point=point, ordinary=ordinary_frame):
                if data["flags"] != 2:
                    return ordinary(data, variant=variant)
                tick = point.move.get("tick")
                authored = bool(tick and (data == tick["frame"] or variant and data in tick["frame"]["variants"]))
                if (point.current not in BRASS or not authored or data["destroy"]
                        or data["hit"] or data["clear_hit"] or data["spawns"]
                        or not point.slot(6) or point.slot(0x7b) <= 0):
                    raise UnsupportedTransition("unreviewed temporary Big Band armor record")
                # The same original 0049ADD5..0049AFD1 save/restore pass
                # computes incoming descriptor properties for this script.
                temporary_incoming(point)
                return ordinary(dict(data, flags=0), variant=True)

            def animate(point=point, ordinary=ordinary_animate):
                if point.incoming is not None and point.current in BRASS and point.slot(0x7b) > 0:
                    record, = struct.unpack("<i", point.native.cpu.mem_read(point.actor + 0x3a4, 4))
                    point.apply_record(record)
                    point.set(6, 0)
                    point.set(7, 0)
                    result = record
                else:
                    result = ordinary()
                if getattr(point, "_armor_temp_read", False) and point.incoming is not None:
                    if point.current not in BRASS or point.slot(0x7b) < 0:
                        raise UnsupportedTransition("Big Band armor break needs a separate incoming continuation")
                    point.incoming = None
                point._armor_temp_read = False
                return result

            point.apply_frame, point.animate = frame, animate
        return pair

    scene.participants = create
    return holder
