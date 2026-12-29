"""Honor the original destroyed-entity guard during immediate child scans."""
from functools import wraps
import roster_spawn_scene


def configure(oracle):
    body=roster_spawn_scene._Body
    if getattr(body,'destination_lifetime_guard',False):return
    animate=body.animate
    class Destroyed(Exception):
        def __init__(self,record):self.record=record
    @wraps(animate)
    def guarded(self):
        apply=self.apply_record
        def record(index):
            apply(index)
            # 00498AE0 / 00498E82 stops rescanning when engine byte
            # +366 bit 10 is set. _Body already records that destroy event;
            # the old shared clock only checked the immediate slot 3A.
            if self.dead:raise Destroyed(index)
        self.apply_record=record
        try:
            return animate(self)
        except Destroyed as end:
            return end.record
        finally:
            self.apply_record=apply
    body.animate=guarded
    body.destination_lifetime_guard=True
