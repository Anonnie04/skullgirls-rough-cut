"""Permit independent projectile scans when the point cannot overlap its target.

0058DDA7/0058E260 visit attack sources in creation order; 0058E36A reserves
a recipient only after contact. A geometrically disjoint point descriptor
does not exclude a later projectile. Preserve the refusal for overlapping
point attacks, captures, and all other unsupported batch contexts.
"""
from roster_projectiles import _Batch
from roster_visuals import _disjoint


def configure(oracle):
    if getattr(_Batch, '_disjoint_point_contacts', False):
        return
    ordinary = _Batch.contacts

    def contacts(batch):
        if batch.owner is None:
            return ordinary(batch)
        source, target = batch.pair[batch.owner], batch.pair[1-batch.owner]
        if (not source.hit or source.stamp == batch.consumed[batch.owner]
                or source.holding or target.holding):
            return ordinary(batch)
        # An installed descriptor may outlive its attack rectangles during
        # landing recovery. 0049E470's ordinary strike rectangle scan is
        # empty in that state; the descriptor alone cannot hit a recipient.
        empty_strike = not source.hit['height'] & 4 and not batch.scene.geometry(source)[0]
        if not empty_strike and not _disjoint(batch.scene, source, target):
            return ordinary(batch)
        # Bypass only the Python fixture's blanket concurrency refusal.
        # No native descriptor, actor state, contact stamp or result changes.
        # The point's ordinary original contact scan still runs afterward.
        descriptor = source.hit
        try:
            source.hit = None
            return ordinary(batch)
        finally:
            source.hit = descriptor

    _Batch.contacts = contacts
    _Batch._disjoint_point_contacts = True
